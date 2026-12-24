#include "crab_link.h"
#include <string.h>

#ifndef CL_ENABLE_TEST_WAIT
#define CL_ENABLE_TEST_WAIT 0
#endif

static uint16_t crc16_ccitt(const uint8_t* p, size_t n) {
    uint16_t c = 0xffff;
    while (n--) {
        c ^= (uint16_t)(*p++) << 8;
        for (int b = 0; b < 8; b++) {
            c = (c & 0x8000) ? (uint16_t)((c << 1) ^ 0x1021) : (uint16_t)(c << 1);
        }
    }
    return c;
}

void cl_encode(const cl_frame* f, uint8_t b[14]) {
    b[0] = 0xa5;
    b[1] = 0x5a;
    b[2] = 1;
    b[3] = f->kind;
    for (int i = 0; i < 4; i++) b[4 + i] = (uint8_t)(f->session >> (8 * i));
    b[8] = (uint8_t)f->seq;
    b[9] = (uint8_t)(f->seq >> 8);
    b[10] = f->op;
    b[11] = f->arg;
    uint16_t c = crc16_ccitt(b + 2, 10);
    b[12] = (uint8_t)c;
    b[13] = (uint8_t)(c >> 8);
}

bool cl_decode(const uint8_t b[14], cl_frame* f) {
    if (b[0] != 0xa5 || b[1] != 0x5a || b[2] != 1 ||
        crc16_ccitt(b + 2, 10) != (uint16_t)(b[12] | (b[13] << 8))) {
        return false;
    }
    f->kind = b[3];
    f->session = 0;
    for (int i = 0; i < 4; i++) f->session |= (uint32_t)b[4 + i] << (8 * i);
    f->seq = (uint16_t)(b[8] | (b[9] << 8));
    f->op = b[10];
    f->arg = b[11];
    return true;
}

static void emit_event(cl_link* c, int e, uint16_t s, uint8_t v) {
    if (c->event) c->event(c->user, e, s, v);
}

static void send_frame(cl_link* c, cl_frame f) {
    uint8_t b[14];
    cl_encode(&f, b);
    c->tx(c->user, b, 14);
}

static void reply_frame(cl_link* c, const cl_frame* f, uint8_t kind, uint8_t result) {
    cl_frame r = *f;
    r.kind = kind;
    r.arg = result;
    send_frame(c, r);
}

static void set_face(cl_link* c, uint16_t seq, uint8_t face_id) {
    if (face_id >= CL_FACE_COUNT) return;
    c->face = face_id;
    emit_event(c, CL_EV_FACE, seq, face_id);
}

void cl_init(cl_link* c, bool client, uint32_t session, cl_tx tx, cl_event cb, void* u) {
    memset(c, 0, sizeof(*c));
    c->client = client;
    c->session = session ? session : 1;
    c->next_seq = 1;
    c->active = -1;
    c->face = CL_FACE_ID_IDLE;
    c->tx = tx;
    c->event = cb;
    c->user = u;
}

static void finish_active(cl_link* c, uint8_t result) {
    if (c->active < 0) return;
    cl_cache* x = &c->cache[c->active];
    x->done = true;
    x->result = result;
    cl_frame f = {c->peer, x->seq, CL_DONE, x->op, result};
    send_frame(c, f);
    emit_event(c, CL_EV_DONE, x->seq, result);
    c->active = -1;
}

static void cancel_client(cl_link* c, uint8_t reason) {
    c->ready = false;
    c->hello_sent = false;
    c->hello_tries = 0;
    // New connection epoch; never replay pending commands across reconnect/reboot.
    c->session++;
    if (!c->session) c->session = 1;
    c->next_seq = 1;
    for (int i = 0; i < 2; i++) {
        if (c->pending[i].used) {
            emit_event(c, CL_EV_ERROR, c->pending[i].frame.seq, reason);
            c->pending[i].used = false;
        }
    }
    emit_event(c, CL_EV_SAFE, 0, reason);
}

static void handle_server(cl_link* c, const cl_frame* f, uint32_t now) {
    if (f->kind == CL_HELLO) {
        if (!f->session || f->seq || f->op || f->arg) return;
        if (f->session != c->peer) {
            for (int i = 0; i < 4; i++) {
                if (c->retired[i] == f->session) {
                    reply_frame(c, f, CL_ERR, CL_SESSION);
                    return;
                }
            }
            finish_active(c, CL_CANCELLED);
            if (c->peer) c->retired[c->retired_next++ % 4] = c->peer;
            memset(c->cache, 0, sizeof(c->cache));
            c->high_seq = 0;
            c->cache_next = 0;
            c->peer = f->session;
        }
        c->ready = true;
        c->last_rx = now;
        reply_frame(c, f, CL_READY, CL_OK);
        emit_event(c, CL_EV_READY, 0, 0);
        return;
    }
    if (f->kind != CL_CMD && f->kind != CL_PING) return;
    if (!c->ready || f->session != c->peer) {
        reply_frame(c, f, CL_ERR, CL_SESSION);
        return;
    }
    if (f->kind == CL_PING) {
        if (f->seq || f->op || f->arg) return;
        c->last_rx = now;
        reply_frame(c, f, CL_PONG, CL_OK);
        return;
    }
    if (!f->seq) {
        reply_frame(c, f, CL_ERR, CL_BAD);
        return;
    }
    for (int i = 0; i < 8; i++) {
        if (c->cache[i].used && c->cache[i].seq == f->seq) {
            cl_cache* x = &c->cache[i];
            if (x->op != f->op || x->arg != f->arg) {
                reply_frame(c, f, CL_ERR, CL_CONFLICT);
                return;
            }
            c->last_rx = now;
            reply_frame(c, f, CL_ACK, CL_OK);
            if (x->done) reply_frame(c, f, CL_DONE, x->result);
            return;
        }
    }
    if (f->seq <= c->high_seq) {
        reply_frame(c, f, CL_ERR, CL_STALE);
        return;
    }
    if (f->op < CL_STATUS || f->op > CL_FACE_SET || (!CL_ENABLE_TEST_WAIT && f->op == CL_TEST_WAIT)) {
        reply_frame(c, f, CL_ERR, CL_DISABLED);
        return;
    }
    if (f->op == CL_TEST_WAIT) {
        if (!f->arg || f->arg > 200) {
            reply_frame(c, f, CL_ERR, CL_BAD);
            return;
        }
    } else if (f->op == CL_FACE_SET) {
        if (f->arg >= CL_FACE_COUNT) {
            reply_frame(c, f, CL_ERR, CL_BAD);
            return;
        }
    } else {
        if (f->arg != 0) {
            reply_frame(c, f, CL_ERR, CL_BAD);
            return;
        }
    }
    if (f->op == CL_TEST_WAIT && c->active >= 0) {
        reply_frame(c, f, CL_ERR, CL_BUSY);
        return;
    }
    int i = c->cache_next++ % 8;
    if (i == c->active) i = c->cache_next++ % 8;
    cl_cache* x = &c->cache[i];
    *x = (cl_cache){true, false, f->seq, f->op, f->arg, 0};
    c->high_seq = f->seq;
    c->last_rx = now;
    reply_frame(c, f, CL_ACK, CL_OK);
    emit_event(c, CL_EV_STARTED, f->seq, f->op);

    if (f->op == CL_TEST_WAIT) {
        c->active = i;
        c->finish_at = now + (uint32_t)f->arg * 10;
        return;
    }
    if (f->op == CL_STOP) {
        finish_active(c, CL_CANCELLED);
        set_face(c, f->seq, CL_FACE_ID_CALM);
        emit_event(c, CL_EV_SAFE, 0, CL_STOPPED);
        x->result = CL_STOPPED;
    } else if (f->op == CL_FACE_IDLE) {
        set_face(c, f->seq, CL_FACE_ID_IDLE);
        x->result = CL_OK;
    } else if (f->op == CL_FACE_TALK) {
        set_face(c, f->seq, CL_FACE_ID_TALK);
        x->result = CL_OK;
    } else if (f->op == CL_FACE_SET) {
        set_face(c, f->seq, f->arg);
        x->result = CL_OK;
    } else {
        x->result = (c->active >= 0) ? CL_BUSY : CL_OK;
    }
    x->done = true;
    reply_frame(c, f, CL_DONE, x->result);
}

static void handle_receive(cl_link* c, const cl_frame* f, uint32_t now) {
    if (!c->client) {
        handle_server(c, f, now);
        return;
    }
    if (f->session != c->session) return;
    if (f->kind == CL_READY) {
        if (f->seq || f->op || f->arg || !c->hello_sent) return;
        c->ready = true;
        c->last_rx = now;
        c->last_ping = now;
        c->hello_tries = 0;
        emit_event(c, CL_EV_READY, 0, 0);
        return;
    }
    if (f->kind == CL_PONG) {
        if (!c->ready || f->seq || f->op || f->arg) return;
        c->last_rx = now;
        return;
    }
    if (f->kind != CL_ACK && f->kind != CL_DONE && f->kind != CL_ERR) return;
    if (!c->ready) return;
    if (f->kind == CL_ACK && f->arg != CL_OK) return;
    if (f->kind == CL_ERR && f->arg == CL_SESSION) {
        cancel_client(c, CL_SESSION);
        return;
    }
    for (int i = 0; i < 2; i++) {
        if (c->pending[i].used && c->pending[i].frame.seq == f->seq && c->pending[i].frame.op == f->op) {
            cl_pending* x = &c->pending[i];
            c->last_rx = now;
            if (f->kind == CL_ACK) {
                if (!x->acked) {
                    x->acked = true;
                    x->retries = 0;
                    emit_event(c, CL_EV_ACK, f->seq, 0);
                }
            } else {
                emit_event(c, f->kind == CL_DONE ? CL_EV_DONE : CL_EV_ERROR, f->seq, f->arg);
                x->used = false;
            }
            return;
        }
    }
}

void cl_feed(cl_link* c, const uint8_t* p, size_t n, uint32_t now) {
    while (n--) {
        if (c->n && (uint32_t)(now - c->last_byte) > 30) c->n = 0;
        c->last_byte = now;
        c->rx[c->n++] = *p++;
        if (c->n == 14) {
            cl_frame f;
            if (cl_decode(c->rx, &f)) {
                c->n = 0;
                handle_receive(c, &f, now);
            } else {
                memmove(c->rx, c->rx + 1, 13);
                c->n = 13;
            }
        }
    }
}

bool cl_request(cl_link* c, uint8_t op, uint8_t arg, uint32_t now) {
    if (!c->client || !c->ready) return false;
    if (c->next_seq == 65535) {
        if (!c->pending[0].used && !c->pending[1].used) cancel_client(c, CL_STALE);
        return false;
    }
    if (c->pending[0].used && op != CL_STOP) return false;
    if (c->pending[1].used) return false;
    int i = c->pending[0].used ? 1 : 0;
    cl_pending* x = &c->pending[i];
    memset(x, 0, sizeof(*x));
    x->used = true;
    x->started = x->sent = now;
    x->frame = (cl_frame){c->session, c->next_seq++, CL_CMD, op, arg};
    send_frame(c, x->frame);
    return true;
}

void cl_tick(cl_link* c, uint32_t now) {
    if (!c->client) {
        if (c->ready && (uint32_t)(now - c->last_rx) > 1500) {
            finish_active(c, CL_LOST);
            set_face(c, 0, CL_FACE_ID_IDLE);
            c->ready = false;
            emit_event(c, CL_EV_SAFE, 0, CL_LOST);
        } else if (c->active >= 0 && (int32_t)(now - c->finish_at) >= 0) {
            finish_active(c, CL_OK);
        }
        return;
    }
    if (c->ready && (uint32_t)(now - c->last_rx) > 1500) cancel_client(c, CL_LOST);
    if (!c->ready) {
        uint32_t gap = c->hello_tries >= 4 ? 1000 : 300;
        if (!c->hello_sent || (uint32_t)(now - c->last_hello) >= gap) {
            if (c->hello_tries >= 4) c->hello_tries = 0;
            send_frame(c, (cl_frame){c->session, 0, CL_HELLO, 0, 0});
            c->last_hello = now;
            c->hello_sent = true;
            c->hello_tries++;
        }
        return;
    }
    if ((uint32_t)(now - c->last_ping) >= 500) {
        send_frame(c, (cl_frame){c->session, 0, CL_PING, 0, 0});
        c->last_ping = now;
    }
    for (int i = 0; i < 2; i++) {
        if (c->pending[i].used) {
            cl_pending* x = &c->pending[i];
            bool due = x->acked ? (uint32_t)(now - x->started) >= 2500 : true;
            if (due && (uint32_t)(now - x->sent) >= 300) {
                if (x->retries >= 3) {
                    cancel_client(c, CL_TIMEOUT);
                    return;
                }
                send_frame(c, x->frame);
                x->sent = now;
                x->retries++;
            }
        }
    }
}
