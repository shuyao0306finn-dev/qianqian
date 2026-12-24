#include <cassert>
#include <cstdio>
#include <string>
#include <vector>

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
    Pipe pipe;
    Endpoint s3, s2;
    CrabCloudCoordinator coord;
    s3.pipe = &pipe;
    s2.pipe = &pipe;
    s3.is_s3 = true;
    s2.is_s3 = false;
    s3.coord = &coord;

    uint32_t now = 1000;
    s2.engine.begin(now);
    cl_init(&s2.link, false, 1, tx_cb, ev_cb, &s2);
    cl_init(&s3.link, true, 0x3001, tx_cb, ev_cb, &s3);
    coord.Init(&s3.link, now, 0xCAFEBABEu);

    pump(s3, s2, pipe, now, 100);
    assert(s3.link.ready && s2.link.ready);

    // 1. Fix verification: FocusDnd entry AFTER AbortSpeaking/OnStopInterrupt MUST settle on FACE_FOCUS(13), NOT FACE_CALM(12)!
    coord.UpdateShanghaiTime(14, 0, now);
    coord.OnStatusString("speaking", now);
    coord.OnEmotionString("happy", now);
    pump(s3, s2, pipe, now, 60);
    assert(s2.engine.currentFace() == FACE_HAPPY);

    // Simulate MCP self.crab.set_mode("focus_dnd") -> AbortSpeaking -> SettleFocusDndQuietFace
    assert(coord.SetUserMode(CrabUserMode::FocusDnd, now) == SFX_COUNT);  // Zero default SFX!
    auto stop_dec = coord.OnStopInterrupt(now);
    assert(stop_dec.suppress_speech && stop_dec.sfx_to_tts_gap_ms == 0u);
    coord.SettleFocusDndQuietFace(now);
    pump(s3, s2, pipe, now, 80);
    assert(s2.engine.currentFace() == FACE_FOCUS);

    // Same FocusDnd entry at Shanghai night 23:45 -> settles cleanly on FACE_SLEEP(22)
    coord.UpdateShanghaiTime(23, 45, now);
    pump(s3, s2, pipe, now, 60);
    assert(s2.engine.currentFace() == FACE_SLEEP);

    // 2. Verify all 16 SFX routes + quiet/DND/speech gates
    assert(CrabMapFaceToSfx(FACE_WAKE) == SFX_WAKE);
    assert(CrabMapFaceToSfx(FACE_LISTEN) == SFX_LISTEN);
    assert(CrabMapFaceToSfx(FACE_THINK) == SFX_THINK);
    assert(CrabMapFaceToSfx(FACE_ERROR) == SFX_ERROR);
    assert(CrabMapFaceToSfx(FACE_HAPPY) == SFX_HAPPY);
    assert(CrabMapFaceToSfx(FACE_WINK) == SFX_WINK);
    assert(CrabMapFaceToSfx(FACE_LAUGH) == SFX_LAUGH);
    assert(CrabMapFaceToSfx(FACE_LOVE) == SFX_LOVE);
    assert(CrabMapFaceToSfx(FACE_PARTY) == SFX_PARTY);
    assert(CrabMapFaceToSfx(FACE_CALM) == SFX_CALM);
    assert(CrabMapFaceToSfx(FACE_SURE) == SFX_SURE);
    assert(CrabMapFaceToSfx(FACE_SERIOUS) == SFX_SERIOUS);
    assert(CrabMapFaceToSfx(FACE_CHECKIN) == SFX_CHECKIN);
    assert(CrabMapFaceToSfx(FACE_TEARY) == SFX_TEARY);
    assert(CrabMapFaceToSfx(FACE_SURPRISE) == SFX_SURPRISE);

    // Night blocks Boot SFX; daytime + Companion allows Boot SFX
    assert(!coord.RouteBootSfx().should_play);
    coord.UpdateShanghaiTime(11, 0, now);
    coord.SetUserMode(CrabUserMode::Companion, now);
    auto boot_plan = coord.RouteBootSfx();
    assert(boot_plan.should_play && boot_plan.sfx_id == SFX_BOOT);

    // Emotion SFX blocked while speaking (never overlaps TTS!)
    coord.OnStatusString("speaking", now);
    auto during_tts = coord.OnEmotionString("happy", now);
    assert(!during_tts.should_play && during_tts.gate == CrabSfxGateResult::BlockedSpeechActive);
    coord.OnStatusString("idle", now);
    pump(s3, s2, pipe, now, 60);

    // 3. End-to-end proactive check-in loop: 90-120m -> FACE_CHECKIN(17) -> PlaybackIdle -> 10s -> 180m -> 2x backoff_silent
    uint32_t due1 = coord.policy().next_checkin_due_ms();
    assert(due1 > now);
    now = due1;
    assert(coord.PollAndStartProactiveCheckin(now));
    pump(s3, s2, pipe, now, 60);
    assert(s2.engine.currentFace() == FACE_CHECKIN);
    assert(coord.policy().checkin_phase() == CrabCheckinPhase::Playing);

    // Playback finishes after 2s -> starts 10s reply window
    now += 2000;
    coord.OnAudioPlaybackIdle(now);
    assert(coord.policy().checkin_phase() == CrabCheckinPhase::AwaitingReply);

    // 10s passes unanswered -> 1st miss -> 180m backoff & face returns to FACE_IDLE
    pump(s3, s2, pipe, now, 10200);
    assert(coord.policy().unanswered_count() == 1);
    assert(!coord.policy().backoff_silent());
    assert(s2.engine.currentFace() == FACE_IDLE);

    // 180m later -> 2nd check-in unanswered -> backoff_silent
    now = coord.policy().next_checkin_due_ms();
    assert(coord.PollAndStartProactiveCheckin(now));
    coord.OnAudioPlaybackIdle(now + 1500);
    now += 1500;
    pump(s3, s2, pipe, now, 10200);
    assert(coord.policy().unanswered_count() == 2);
    assert(coord.policy().backoff_silent());
    assert(!coord.PollAndStartProactiveCheckin(now + 9999999));

    // User wake clears backoff_silent cleanly
    coord.OnWakeWordDetected(now);
    assert(!coord.policy().backoff_silent());
    assert(coord.policy().unanswered_count() == 0);

    // 4. C++ runtime stage-word sanitizer & motion guardrail verification
    std::string cleaned = CrabSanitizeSpokenText(
        "\xE3\x80\x90\xE5\xAE\xB3\xE7\xBE\x9E\xE5\x9C\xB0\xE6\xAD\xAA\xE5\xA4\xB4\xE3\x80\x91"
        "**\xE5\xA4\xAA\xE6\xA3\x92\xE4\xBA\x86!** `UART1(TX=9, RX=10)` DFR0753(5V) "
        "\xEF\xBC\x88\xE6\x8C\xA5\xE6\x8C\xA5\xE5\xA4\xA7\xE9\x92\xB3\xE5\xAD\x90\xEF\xBC\x89",
        false);
    assert(cleaned.find("\xE5\xAE\xB3\xE7\xBE\x9E") == std::string::npos);
    assert(cleaned.find("\xE6\x8C\xA5\xE6\x8C\xA5") == std::string::npos);
    assert(cleaned.find('*') == std::string::npos);
    assert(cleaned.find('`') == std::string::npos);
    assert(cleaned.find("UART1(TX=9, RX=10)") != std::string::npos);
    assert(cleaned.find("DFR0753(5V)") != std::string::npos);
    assert(CrabSanitizeSpokenText("should be silent", true).empty());

    auto mg = CrabEvaluateMotionIntent("ACT_WAVE_RIGHT");
    assert(!mg.approved && !mg.executed && std::string(mg.degraded_to) == "ACT_NONE");

    // 5. A81: All 24 expressive faces (6..29) resolvable; 0..5 strictly rejected
    const char* all24_en[24] = {
        "happy", "wink", "laugh", "love", "starry", "playful",
        "calm", "focus", "sure", "serious", "curious", "checkin",
        "surprise", "shy", "angry", "comfort", "sleep", "party",
        "teary", "cry", "sweat", "dizzy", "coding", "coffee"
    };
    for (int i = 0; i < 24; ++i) {
        CrabFaceId f = CrabResolveExpressionName(all24_en[i]);
        assert(static_cast<int>(f) == (6 + i));
    }
    assert(CrabResolveExpressionName("idle") == FACE_COUNT);
    assert(CrabResolveExpressionName("wake") == FACE_COUNT);
    assert(CrabResolveExpressionName("listen") == FACE_COUNT);
    assert(CrabResolveExpressionName("think") == FACE_COUNT);
    assert(CrabResolveExpressionName("talk") == FACE_COUNT);
    assert(CrabResolveExpressionName("error") == FACE_COUNT);
    assert(CrabResolveExpressionName("FACE_ERROR") == FACE_COUNT);

    // Explicit expression survives "neutral" & state transitions, ends on P0 STOP
    coord.OnStatusString("listening", now);
    CrabFaceId out_face = FACE_COUNT;
    assert(coord.SetExplicitExpressionByName("\xE6\x95\xB2\xE4\xBB\xA3\xE7\xA0\x81", now, 6000, &out_face)); // 敲代码
    assert(out_face == FACE_CODING);
    pump(s3, s2, pipe, now, 120);
    assert(s2.engine.currentFace() == FACE_CODING);
    // Boilerplate "neutral" must NOT wipe active explicit expression
    coord.OnEmotionString("neutral", now);
    coord.OnStatusString("speaking", now);
    pump(s3, s2, pipe, now, 120);
    assert(s2.engine.currentFace() == FACE_CODING);
    // P0 STOP overrides immediately to FACE_CALM(12)
    coord.OnStopInterrupt(now);
    pump(s3, s2, pipe, now, 120);
    assert(s2.engine.currentFace() == FACE_CALM);

    // Direct Chinese STT phrase matching (and zero false trigger on control phrases)
    coord.OnWakeWordDetected(now);
    coord.OnStatusString("listening", now);
    assert(coord.OnUserSpeechText("\xE7\xBB\x99\xE6\x88\x91\xE5\x81\x9A\xE4\xB8\xAA\xE6\x98\x9F\xE6\x98\x9F\xE7\x9C\xBC", now) == FACE_STARRY); // 给我做个星星眼
    pump(s3, s2, pipe, now, 120);
    assert(s2.engine.currentFace() == FACE_STARRY);
    assert(CrabMatchUserExpressionSpeech("\xE9\x97\xAD\xE5\x98\xB4\xE5\xBC\x80\xE5\xBF\x83") == FACE_COUNT); // 闭嘴开心 -> ignored
    assert(CrabMatchUserExpressionSpeech("\xE5\xAE\x9A\xE4\xB8\x80\xE4\xB8\xAA\xE9\x97\xB9\xE9\x92\x9F\xE5\x92\x96\xE5\x95\xA1") == FACE_COUNT); // 闹钟 -> ignored
    assert(CrabMatchUserExpressionSpeech("\xE5\xBA\x86\xE7\xA5\x9D\xE6\xB4\xBE\xE5\xAF\xB9") == FACE_PARTY); // 庆祝派对
    coord.OnStatusString("idle", now);
    now += 8000;
    coord.Tick(now);
    pump(s3, s2, pipe, now, 120);
    assert(s2.engine.currentFace() == FACE_IDLE);

    // 6. A81: Local countdown timer & wall-clock alarm tests
    uint32_t tid = 0;
    assert(!coord.ScheduleCountdownTimer(3, "too_short", now, &tid));
    assert(!coord.ScheduleCountdownTimer(90000, "too_long", now, &tid));
    assert(coord.ScheduleCountdownTimer(10, "drink_water", now, &tid));
    assert(tid == 1 && coord.alarms().ActiveCount() == 1);
    auto list_json = coord.alarms().FormatListJson(now, 0);
    assert(list_json.find("\"drink_water\"") != std::string::npos);

    // Before due -> no chime
    auto p0 = coord.PollAlarms(now + 5000, 0);
    assert(!p0.fired_now && !p0.should_chime && !p0.ringing);
    // At due -> fires + 4 chimes + FACE_CHECKIN(17) on S2
    uint64_t t_fire = static_cast<uint64_t>(now) + 10000ULL;
    int chimes = 0;
    for (int sec = 0; sec <= 10; ++sec) {
        uint64_t t_cur = t_fire + static_cast<uint64_t>(sec) * 1000ULL;
        auto pr = coord.PollAlarms(t_cur, 0);
        if (sec == 0) assert(pr.fired_now && pr.ringing);
        if (pr.should_chime) ++chimes;
        if (sec == 1) {
            uint32_t t32 = static_cast<uint32_t>(t_cur);
            pump(s3, s2, pipe, t32, 120);
            assert(s2.engine.currentFace() == FACE_CHECKIN);
        }
    }
    assert(chimes == 4);
    assert(!coord.alarms().IsRinging());

    // Wall-clock alarm: unsynced rejected; synced wraps tomorrow if time passed; cancel works
    uint32_t aid = 0, adelay = 0;
    assert(!coord.ScheduleWallClockAlarm(8, 30, "wake", 1000, 14, 0, 0, &aid, &adelay));
    int64_t epoch_base = 1798100000LL;  // > 2025
    assert(coord.ScheduleWallClockAlarm(8, 30, "morning", epoch_base, 14, 0, 0, &aid, &adelay));
    assert(adelay == (18 * 3600 + 30 * 60));
    assert(coord.alarms().ActiveCount() == 1);
    // Fire at exact epoch, then wake word dismisses immediately
    auto pf = coord.PollAlarms(t_fire + 20000ULL, epoch_base + adelay);
    assert(pf.fired_now && pf.should_chime && pf.ringing);
    coord.OnWakeWordDetected(static_cast<uint32_t>(t_fire + 20500ULL));
    assert(!coord.alarms().IsRinging());

    // Cancel all
    assert(coord.ScheduleCountdownTimer(60, "c1", t_fire + 21000ULL, &tid));
    assert(coord.ScheduleCountdownTimer(120, "c2", t_fire + 21000ULL, &tid));
    assert(coord.CancelAlarm(0, static_cast<uint32_t>(t_fire + 21500ULL)) == 2);
    assert(coord.alarms().ActiveCount() == 0);

    std::printf("A81_UNIFIED_HOST_TESTS_PASS focus_dnd_fixed=1 sfx_routes=16 proactive_loop=1 text_guard=1 faces24=1 alarms=1\n");
    return 0;
}
