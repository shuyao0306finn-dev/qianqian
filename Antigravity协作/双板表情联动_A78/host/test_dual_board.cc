#include <cassert>
#include <cstdio>
#include <cstring>
#include <vector>

#include "../firmware/main/crab_link.h"
#include "../firmware/main/crab_faces.h"
#include "../firmware/main/crab_face_bridge.h"

static_assert(!CRAB_DEBUG_BORDER, "V31 must be borderless");
static_assert(FACE_COUNT == 30 && CRAB_EYE_W == 16 && CRAB_EYE_H == 22 && CRAB_EYE_GAP == 62, "V31 geometry mismatch");
static_assert(sizeof(CrabFaceEngine::fb) == 512, "Framebuffer size mismatch");

struct SimWire {
    std::vector<uint8_t> s3_to_s2;
    std::vector<uint8_t> s2_to_s3;
    bool cut = false;
    bool drop_next_s2_to_s3_ack = false;
    bool inject_noise_before_next_s3_tx = false;
};

struct SimBoard {
    cl_link link{};
    CrabFaceEngine engine{};
    CrabFaceBridge bridge{};
    SimWire* wire = nullptr;
    bool is_s3 = false;

    int ready_count = 0;
    int done_count = 0;
    int err_count = 0;
    int safe_count = 0;
    int face_events = 0;
    uint8_t last_err = 0;
    uint8_t last_safe = 0;
    uint8_t last_face = 255;
};

static void sim_tx(void* user, const uint8_t* p, size_t n) {
    auto* b = static_cast<SimBoard*>(user);
    if (b->wire->cut) return;
    if (b->is_s3) {
        if (b->wire->inject_noise_before_next_s3_tx) {
            b->wire->inject_noise_before_next_s3_tx = false;
            const uint8_t garbage[] = {0x00, 0xFF, 0xA5, 0x11, 0x5A, 0x99};
            b->wire->s3_to_s2.insert(b->wire->s3_to_s2.end(), garbage, garbage + sizeof(garbage));
        }
        b->wire->s3_to_s2.insert(b->wire->s3_to_s2.end(), p, p + n);
    } else {
        if (b->wire->drop_next_s2_to_s3_ack && n == 14) {
            cl_frame f{};
            if (cl_decode(p, &f) && (f.kind == CL_ACK || f.kind == CL_DONE)) {
                b->wire->drop_next_s2_to_s3_ack = false;
                return;  // drop once to verify retry + server cache dedup
            }
        }
        b->wire->s2_to_s3.insert(b->wire->s2_to_s3.end(), p, p + n);
    }
}

static void sim_event(void* user, int ev, uint16_t seq, uint8_t val) {
    (void)seq;
    auto* b = static_cast<SimBoard*>(user);
    if (ev == CL_EV_READY) {
        b->ready_count++;
        if (b->is_s3) b->bridge.ResetLinkSync();
    } else if (ev == CL_EV_DONE) {
        b->done_count++;
    } else if (ev == CL_EV_ERROR) {
        b->err_count++;
        b->last_err = val;
    } else if (ev == CL_EV_SAFE) {
        b->safe_count++;
        b->last_safe = val;
        if (b->is_s3) b->bridge.ResetLinkSync();
    } else if (ev == CL_EV_FACE) {
        b->face_events++;
        b->last_face = val;
        if (!b->is_s3) {
            b->engine.setFace(static_cast<CrabFaceId>(val), 0);
        }
    }
}

static void step_sim(SimBoard& s3, SimBoard& s2, SimWire& wire, uint32_t& now, uint32_t ms, uint32_t dt = 10) {
    for (uint32_t elapsed = 0; elapsed < ms; elapsed += dt) {
        now += dt;
        if (!wire.s3_to_s2.empty()) {
            auto buf = wire.s3_to_s2;
            wire.s3_to_s2.clear();
            cl_feed(&s2.link, buf.data(), buf.size(), now);
        }
        if (!wire.s2_to_s3.empty()) {
            auto buf = wire.s2_to_s3;
            wire.s2_to_s3.clear();
            cl_feed(&s3.link, buf.data(), buf.size(), now);
        }
        cl_tick(&s2.link, now);
        cl_tick(&s3.link, now);
        s3.bridge.SyncToLink(&s3.link, now);
    }
}

static size_t count_lit_pixels(const uint8_t fb[512]) {
    size_t lit = 0;
    for (size_t i = 0; i < 512; ++i) {
        uint8_t b = fb[i];
        while (b) {
            lit += (b & 1u);
            b >>= 1u;
        }
    }
    return lit;
}

int main() {
    SimWire wire;
    SimBoard s3;
    SimBoard s2;
    s3.wire = &wire;
    s2.wire = &wire;
    s3.is_s3 = true;
    s2.is_s3 = false;

    uint32_t now = 1000;
    s2.engine.begin(now);
    cl_init(&s2.link, false, 1, sim_tx, sim_event, &s2);
    cl_init(&s3.link, true, 0x1001, sim_tx, sim_event, &s3);

    // 1. Handshake HELLO -> READY
    step_sim(s3, s2, wire, now, 100);
    assert(s3.link.ready && s2.link.ready);
    assert(s3.ready_count == 1 && s2.ready_count == 1);
    assert(s2.engine.currentFace() == FACE_IDLE);

    // 2. Full 21 official xiaozhi emotions during TALK -> S2 OLED framebuffer verification
    struct EmotionCase {
        const char* tag;
        CrabFaceId expected;
    };
    const EmotionCase official_emotions[] = {
        {"neutral",     FACE_TALK},
        {"happy",       FACE_HAPPY},
        {"laughing",    FACE_LAUGH},
        {"funny",       FACE_PLAYFUL},
        {"sad",         FACE_TEARY},
        {"angry",       FACE_ANGRY},
        {"crying",      FACE_CRY},
        {"loving",      FACE_LOVE},
        {"embarrassed", FACE_SHY},
        {"surprised",   FACE_SURPRISE},
        {"shocked",     FACE_DIZZY},
        {"thinking",    FACE_CURIOUS},
        {"winking",     FACE_WINK},
        {"cool",        FACE_SURE},
        {"relaxed",     FACE_COFFEE},
        {"delicious",   FACE_STARRY},
        {"kissy",       FACE_LOVE},
        {"confident",   FACE_SURE},
        {"sleepy",      FACE_SLEEP},
        {"silly",       FACE_PLAYFUL},
        {"confused",    FACE_SWEAT},
    };

    s3.bridge.OnDeviceState(CrabDeviceState::Talk, now);
    for (const auto& tc : official_emotions) {
        s3.bridge.OnCloudEmotion(tc.tag, now);
        step_sim(s3, s2, wire, now, 60);
        assert(s2.link.face == static_cast<uint8_t>(tc.expected));
        assert(s2.engine.currentFace() == tc.expected);
        s2.engine.render(now);
        assert(count_lit_pixels(s2.engine.fb) > 20);
    }

    // 3. Anti-forgery check: untrusted LLM strings MUST NOT forge device states 0..5
    assert(CrabMapCloudEmotion("FACE_IDLE") == FACE_COUNT);
    assert(CrabMapCloudEmotion("FACE_WAKE") == FACE_COUNT);
    assert(CrabMapCloudEmotion("FACE_LISTEN") == FACE_COUNT);
    assert(CrabMapCloudEmotion("FACE_THINK") == FACE_COUNT);
    assert(CrabMapCloudEmotion("FACE_TALK") == FACE_COUNT);
    assert(CrabMapCloudEmotion("FACE_ERROR") == FACE_COUNT);
    assert(CrabMapCloudEmotion("error") == FACE_COUNT);

    // 4. Priority rules: Device states override LLM emotion + Post-talk 2500ms hold
    s3.bridge.OnDeviceState(CrabDeviceState::Talk, now);
    s3.bridge.OnCloudEmotion("happy", now);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_HAPPY);

    // Talk finishes -> holds FACE_HAPPY for 2500ms
    s3.bridge.OnDeviceState(CrabDeviceState::Idle, now);
    step_sim(s3, s2, wire, now, 1000);
    assert(s2.engine.currentFace() == FACE_HAPPY);

    // After >2500ms -> returns to mode idle (Companion -> FACE_IDLE)
    step_sim(s3, s2, wire, now, 1700);
    assert(s2.engine.currentFace() == FACE_IDLE);

    // FocusDnd idle -> FACE_FOCUS, QuietNight -> FACE_SLEEP
    s3.bridge.SetMode(CrabUserMode::FocusDnd);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_FOCUS);

    s3.bridge.SetQuietNight(true);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_SLEEP);

    // Hardware Listen/Think/Error override QuietNight and any late cloud emotion
    s3.bridge.OnDeviceState(CrabDeviceState::Listen, now);
    s3.bridge.OnCloudEmotion("laughing", now);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_LISTEN);

    s3.bridge.OnDeviceState(CrabDeviceState::Think, now);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_THINK);

    s3.bridge.OnDeviceState(CrabDeviceState::Error, now);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_ERROR);

    // Reset mode for next tests
    s3.bridge.SetQuietNight(false);
    s3.bridge.SetMode(CrabUserMode::Companion);
    s3.bridge.OnDeviceState(CrabDeviceState::Talk, now);
    s3.bridge.OnCloudEmotion("FACE_PARTY", now);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_PARTY);

    // 5. P0 STOP -> CL_STOP -> S2 switches immediately to FACE_CALM(12) and blocks late emotion
    s3.bridge.TriggerStop(now);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_CALM);
    assert(s2.last_safe == CL_STOPPED);
    s3.bridge.OnCloudEmotion("happy", now);  // late packet from cancelled turn
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_CALM);

    // Wake clears stop latch
    s3.bridge.OnDeviceState(CrabDeviceState::Wake, now);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_WAKE);

    // 6. Wire noise resync + dropped ACK retry + server dedup
    wire.inject_noise_before_next_s3_tx = true;
    wire.drop_next_s2_to_s3_ack = true;
    s3.bridge.OnDeviceState(CrabDeviceState::Talk, now);
    s3.bridge.OnCloudEmotion("FACE_CODING", now);
    step_sim(s3, s2, wire, now, 500);
    assert(s2.engine.currentFace() == FACE_CODING);

    // 7. Protocol guardrails: invalid face_id=30 -> CL_BAD; CL_TEST_WAIT disabled -> CL_DISABLED
    int err_before = s3.err_count;
    assert(cl_request(&s3.link, CL_FACE_SET, 30, now));
    step_sim(s3, s2, wire, now, 60);
    assert(s3.err_count == err_before + 1 && s3.last_err == CL_BAD);

    err_before = s3.err_count;
    assert(cl_request(&s3.link, CL_TEST_WAIT, 10, now));
    step_sim(s3, s2, wire, now, 60);
    assert(s3.err_count == err_before + 1 && s3.last_err == CL_DISABLED);

    // 8. 1500ms UART disconnect -> S2 falls back to FACE_IDLE(0), S3 increments session & resyncs on reconnect
    s3.bridge.OnCloudEmotion("FACE_LOVE", now);
    step_sim(s3, s2, wire, now, 60);
    assert(s2.engine.currentFace() == FACE_LOVE);

    uint32_t old_session = s3.link.session;
    wire.cut = true;
    step_sim(s3, s2, wire, now, 1700);
    assert(!s2.link.ready && !s3.link.ready);
    assert(s2.engine.currentFace() == FACE_IDLE);
    assert(s2.last_safe == CL_LOST);
    assert(s3.link.session == old_session + 1);

    // Reconnect wire -> automatic re-handshake + state resync back to FACE_LOVE
    wire.cut = false;
    step_sim(s3, s2, wire, now, 600);
    assert(s3.link.ready && s2.link.ready);
    assert(s2.engine.currentFace() == FACE_LOVE);

    // 9. Verify all 30 CrabFaceId values render cleanly into 512-byte buffer without empty frames
    for (uint8_t fid = 0; fid < FACE_COUNT; ++fid) {
        s2.engine.setFace(static_cast<CrabFaceId>(fid), now);
        s2.engine.render(now + 120);
        assert(count_lit_pixels(s2.engine.fb) > 10);
    }

    std::printf("DUAL_BOARD_HOST_TESTS_PASS emotions=21 faces=30 session_reconnect=%lu\n",
                static_cast<unsigned long>(s3.link.session));
    return 0;
}
