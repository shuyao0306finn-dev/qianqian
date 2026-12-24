#ifndef CRAB_LINK_H
#define CRAB_LINK_H
#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

// Frame kinds (14-byte binary frame: A5 5A | ver=1 | kind | session[4] | seq[2] | op | arg | crc16[2])
enum { CL_HELLO = 1, CL_READY, CL_PING, CL_PONG, CL_CMD, CL_ACK, CL_DONE, CL_ERR };

// Operations (op=6 FACE_SET arg=0..29 approved in 协作/51; TEST_WAIT disabled in production builds)
enum {
    CL_STATUS = 1,
    CL_STOP = 2,
    CL_FACE_IDLE = 3,
    CL_FACE_TALK = 4,
    CL_TEST_WAIT = 5,
    CL_FACE_SET = 6
};

// Result codes
enum {
    CL_OK = 0,
    CL_STOPPED = 1,
    CL_CANCELLED = 2,
    CL_LOST = 3,
    CL_BUSY = 4,
    CL_BAD = 40,
    CL_SESSION = 41,
    CL_CONFLICT = 42,
    CL_STALE = 43,
    CL_DISABLED = 44,
    CL_TIMEOUT = 45
};

// Callback events
enum {
    CL_EV_READY = 1,
    CL_EV_ACK = 2,
    CL_EV_DONE = 3,
    CL_EV_ERROR = 4,
    CL_EV_SAFE = 5,
    CL_EV_STARTED = 6,
    CL_EV_FACE = 7
};

// Canonical face IDs aligned with crab_faces.h v3.1 (0..29)
#define CL_FACE_COUNT 30
#define CL_FACE_ID_IDLE 0
#define CL_FACE_ID_TALK 4
#define CL_FACE_ID_CALM 12

typedef struct {
    uint32_t session;
    uint16_t seq;
    uint8_t kind, op, arg;
} cl_frame;

typedef void (*cl_tx)(void*, const uint8_t*, size_t);
typedef void (*cl_event)(void*, int, uint16_t, uint8_t);

typedef struct {
    bool used, done;
    uint16_t seq;
    uint8_t op, arg, result;
} cl_cache;

typedef struct {
    bool used, acked;
    uint8_t retries;
    uint32_t started, sent;
    cl_frame frame;
} cl_pending;

typedef struct {
    bool client, ready, hello_sent;
    uint32_t session, peer, last_rx, last_ping, last_hello, last_byte, finish_at;
    uint16_t next_seq, high_seq;
    uint8_t hello_tries, cache_next, face, n;
    uint8_t rx[14];
    uint32_t retired[4];
    uint8_t retired_next;
    int active;
    cl_cache cache[8];
    cl_pending pending[2];
    cl_tx tx;
    cl_event event;
    void* user;
} cl_link;

void cl_encode(const cl_frame* f, uint8_t out[14]);
bool cl_decode(const uint8_t in[14], cl_frame* f);
void cl_init(cl_link* c, bool client, uint32_t boot_session, cl_tx tx, cl_event cb, void* user);
void cl_feed(cl_link* c, const uint8_t* p, size_t n, uint32_t now);
void cl_tick(cl_link* c, uint32_t now);
bool cl_request(cl_link* c, uint8_t op, uint8_t arg, uint32_t now);

#ifdef __cplusplus
}
#endif
#endif
