#include <cassert>
#include <cstdio>
#include <vector>

#include "../crab_core/crab_companion_policy.h"
#include "../crab_core/crab_cloud_controller.h"

struct Pipe {
    std::vector<uint8_t> s3_to_s2;
    std::vector<uint8_t> s2_to_s3;
};

struct Endpoint {
    cl_link link{};
    CrabFaceEngine engine{};
    CrabCloudCoordinator* coord = nullptr;
    Pipe* pipe = nullptr;
    bool is_s3 = false;
};

static void tx_cb(void* u, const uint8_t* p, size_t n) {
    auto* ep = static_cast<Endpoint*>(u);
    auto& dst = ep->is_s3 ? ep->pipe->s3_to_s2 : ep->pipe->s2_to_s3;
    dst.insert(dst.end(), p, p + n);
}

static void ev_cb(void* u, int ev, uint16_t seq, uint8_t val) {
    (void)seq;
    auto* ep = static_cast<Endpoint*>(u);
    if (ep->is_s3) {
        if (ev == CL_EV_READY && ep->coord) ep->coord->OnLinkReady();
        if (ev == CL_EV_SAFE && ep->coord) ep->coord->OnLinkSafe();
    } else if (ev == CL_EV_FACE) {
        ep->engine.setFace(static_cast<CrabFaceId>(val), 0);
    }
}

static void pump(Endpoint& s3, Endpoint& s2, Pipe& pipe, uint32_t& now, uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += 10) {
        now += 10;
        if (!pipe.s3_to_s2.empty()) {
            auto b = pipe.s3_to_s2;
            pipe.s3_to_s2.clear();
            cl_feed(&s2.link, b.data(), b.size(), now);
        }
        if (!pipe.s2_to_s3.empty()) {
            auto b = pipe.s2_to_s3;
            pipe.s2_to_s3.clear();
            cl_feed(&s3.link, b.data(), b.size(), now);
        }
        cl_tick(&s2.link, now);
        cl_tick(&s3.link, now);
        if (s3.coord) s3.coord->Tick(now);
    }
}

int main() {
    // 1. Shanghai Quiet Hours boundary test (23:30-08:30 exact)
    assert(!CrabCompanionPolicy::IsMinuteInQuietHours(23, 29));
    assert( CrabCompanionPolicy::IsMinuteInQuietHours(23, 30));
    assert( CrabCompanionPolicy::IsMinuteInQuietHours(0, 0));
    assert( CrabCompanionPolicy::IsMinuteInQuietHours(8, 29));
    assert(!CrabCompanionPolicy::IsMinuteInQuietHours(8, 30));
    assert(!CrabCompanionPolicy::IsMinuteInQuietHours(14, 0));

    // 2. Policy lifecycle: BOOT quiet gate, 90-120 min check-in, 10s reply window -> 180 min -> 2x silent backoff
    CrabCompanionPolicy pol;
    uint32_t now = 1000;
    pol.Init(now, 0x12345678u);
    assert(pol.next_checkin_due_ms() >= now + CrabCompanionPolicy::kCheckinMinMs);
    assert(pol.next_checkin_due_ms() <= now + CrabCompanionPolicy::kCheckinMaxMs);

    // Night quiet blocks BOOT prompt & proactive check-in
    pol.UpdateShanghaiTime(23, 45);
    assert(pol.quiet_hours_active());
    assert(!pol.ShouldPlayBootPrompt());
    assert(pol.EvaluateSfxGate(SFX_BOOT, false, true) == CrabSfxGateResult::BlockedQuietHours);
    assert(!pol.IsProactiveAllowed(CrabDeviceState::Idle));

    // Daytime allows BOOT and proactive check-in
    pol.UpdateShanghaiTime(10, 0);
    assert(!pol.quiet_hours_active());
    assert(pol.ShouldPlayBootPrompt());
    assert(pol.EvaluateSfxGate(SFX_BOOT, false, true) == CrabSfxGateResult::Allow);

    // Advance to first due check-in
    now = pol.next_checkin_due_ms();
    assert(pol.PollProactiveCheckin(now, CrabDeviceState::Idle));
    assert(pol.checkin_phase() == CrabCheckinPhase::Playing);
    // Playback lasts 3 seconds -> 10s reply window starts ONLY after playback ends!
    now += 3000;
    pol.Tick(now);
    assert(pol.checkin_phase() == CrabCheckinPhase::Playing);
    pol.OnCheckinPlaybackFinished(now);
    assert(pol.checkin_phase() == CrabCheckinPhase::AwaitingReply);

    // 9.5s later: still awaiting reply
    now += 9500;
    pol.Tick(now);
    assert(pol.checkin_phase() == CrabCheckinPhase::AwaitingReply);

    // 10s reached without reply -> 1st miss -> 180 min backoff
    now += 500;
    pol.Tick(now);
    assert(pol.unanswered_count() == 1);
    assert(pol.checkin_phase() == CrabCheckinPhase::Scheduled);
    assert(pol.next_checkin_due_ms() == now + CrabCompanionPolicy::kFirstMissBackoffMs);
    assert(!pol.backoff_silent());

    // 180 min later: 2nd check-in also unanswered -> BackoffSilent
    now = pol.next_checkin_due_ms();
    assert(pol.PollProactiveCheckin(now, CrabDeviceState::Idle));
    pol.OnCheckinPlaybackFinished(now + 2000);
    now += 12000;
    pol.Tick(now);
    assert(pol.unanswered_count() == 2);
    assert(pol.backoff_silent());
    assert(!pol.IsProactiveAllowed(CrabDeviceState::Idle));
    assert(pol.EvaluateSfxGate(SFX_CHECKIN, true, true) == CrabSfxGateResult::BlockedBackoffSilent);

    // User wake resets backoff_silent AND preserves FocusDnd if active!
    assert(pol.SetUserMode(CrabUserMode::FocusDnd, now) == SFX_COUNT); // SCN_16 no default SFX!
    auto wake_dec = pol.OnUserWakeOrSpeech(now);
    assert(!wake_dec.suppress_speech);
    assert(wake_dec.sfx_to_tts_gap_ms == 100u);
    assert(pol.user_mode() == CrabUserMode::FocusDnd); // does_not_exit_focus_dnd!
    assert(!pol.backoff_silent());
    assert(pol.unanswered_count() == 0);

    // P0 STOP invalidates old turn token, suppresses speech, zero delay
    uint32_t old_token = pol.turn_token();
    auto stop_dec = pol.TriggerStop(now);
    assert(stop_dec.suppress_speech);
    assert(stop_dec.sfx_to_tts_gap_ms == 0u);
    assert(!pol.IsTurnTokenCurrent(old_token));
    assert(pol.EvaluateSfxGate(SFX_WAKE, false, false) == CrabSfxGateResult::BlockedStopLatched);

    // 3. Full coordinator + dual-board UART simulation verifying xiaozhi Talk->Idle("neutral") grace hold
    Pipe pipe;
    Endpoint s3, s2;
    CrabCloudCoordinator coord;
    s3.pipe = &pipe;
    s2.pipe = &pipe;
    s3.is_s3 = true;
    s2.is_s3 = false;
    s3.coord = &coord;

    now = 5000;
    s2.engine.begin(now);
    cl_init(&s2.link, false, 1, tx_cb, ev_cb, &s2);
    cl_init(&s3.link, true, 0x2001, tx_cb, ev_cb, &s3);
    coord.Init(&s3.link, now);

    pump(s3, s2, pipe, now, 100);
    assert(s3.link.ready && s2.link.ready);

    // Simulate xiaozhi speaking with "loving" emotion, then Idle + auto "neutral"
    coord.OnStatusString("说话中...", now);
    coord.OnEmotionString("loving", now);
    pump(s3, s2, pipe, now, 60);
    assert(s2.engine.currentFace() == FACE_LOVE);

    // xiaozhi HandleStateChangedEvent(Idle): SetStatus("待命") + SetEmotion("neutral")
    coord.OnStatusString("待命", now);
    coord.OnEmotionString("neutral", now);
    pump(s3, s2, pipe, now, 800);
    // Emotion MUST still be held (not wiped by xiaozhi's system neutral!)
    assert(s2.engine.currentFace() == FACE_LOVE);

    // After >2500ms -> drops cleanly to mode idle
    pump(s3, s2, pipe, now, 2000);
    assert(s2.engine.currentFace() == FACE_IDLE);

    // Enter FocusDnd -> FACE_FOCUS (no default SFX)
    assert(coord.SetUserMode(CrabUserMode::FocusDnd, now) == SFX_COUNT);
    pump(s3, s2, pipe, now, 60);
    assert(s2.engine.currentFace() == FACE_FOCUS);

    // Wake in FocusDnd -> FACE_WAKE, then Idle returns to FACE_FOCUS (still in FocusDnd!)
    coord.OnWakeWordDetected(now);
    pump(s3, s2, pipe, now, 60);
    assert(s2.engine.currentFace() == FACE_WAKE);
    assert(coord.policy().user_mode() == CrabUserMode::FocusDnd);
    coord.OnStatusString("待命", now);
    pump(s3, s2, pipe, now, 60);
    assert(s2.engine.currentFace() == FACE_FOCUS);

    // Shanghai 23:40 -> FACE_SLEEP
    coord.UpdateShanghaiTime(23, 40, now);
    pump(s3, s2, pipe, now, 60);
    assert(s2.engine.currentFace() == FACE_SLEEP);

    // P0 Stop -> FACE_CALM(12)
    auto sd = coord.OnStopInterrupt(now);
    assert(sd.suppress_speech && sd.sfx_to_tts_gap_ms == 0u);
    pump(s3, s2, pipe, now, 60);
    assert(s2.engine.currentFace() == FACE_CALM);

    std::printf("A79_POLICY_AND_COORDINATOR_TESTS_PASS\n");
    return 0;
}
