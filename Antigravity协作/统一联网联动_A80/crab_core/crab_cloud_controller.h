#pragma once
#include <stdint.h>
#include <stddef.h>
#include <cstring>

#include "crab_link.h"
#include "crab_faces.h"
#include "crab_sfx.h"
#include "crab_face_bridge.h"
#include "crab_companion_policy.h"
#include "crab_sfx_router.h"
#include "crab_text_guard.h"
#include "crab_alarm_manager.h"
#include "crab_expression_matcher.h"

// ============================================================================
// CrabCloudCoordinator (A81):
// Unites CrabCompanionPolicy + CrabFaceBridge + CrabSfxRouter + CrabTextGuard
// + CrabAlarmManager + CrabExpressionMatcher + crab_link UART client.
//
// A81 additions on top of verified A80:
// 1. Local countdown timer & Shanghai wall-clock alarm manager (up to 8 slots,
//    audible 4-chime alert + FACE_CHECKIN hold, dismissed by stop/wake/cancel).
// 2. Full 24-expression active triggering via MCP self.crab.set_expression
//    AND direct Chinese STT phrase matching (protected against "neutral" wipe).
// 3. Preserves all A80 FocusDnd, 16-SFX, proactive check-in, and P0 STOP rules.
// ============================================================================

class CrabCloudCoordinator {
public:
    void Init(cl_link* link, uint32_t now_ms, uint32_t rng_seed = 0x51A7BEEFu) {
        link_ = link;
        policy_.Init(now_ms, rng_seed);
        bridge_ = CrabFaceBridge{};
        alarms_.Init();
        policy_.ApplyToFaceBridge(bridge_);
        last_idle_enter_ms_ = 0;
        in_post_talk_grace_ = false;
        proactive_checkin_hold_ = false;
    }

    void OnLinkReady() {
        bridge_.ResetLinkSync();
    }

    void OnLinkSafe() {
        bridge_.ResetLinkSync();
    }

    void OnWakeWordDetected(uint32_t now_ms) {
        in_post_talk_grace_ = false;
        proactive_checkin_hold_ = false;
        alarms_.DismissRinging();
        bridge_.SetAlarmRinging(false);
        policy_.OnUserWakeOrSpeech(now_ms);
        policy_.SetSpeechActive(false);
        policy_.ApplyToFaceBridge(bridge_);
        bridge_.OnDeviceState(CrabDeviceState::Wake, now_ms);
        Sync(now_ms);
    }

    CrabCompanionDecision OnStopInterrupt(uint32_t now_ms) {
        in_post_talk_grace_ = false;
        proactive_checkin_hold_ = false;
        alarms_.DismissRinging();
        bridge_.SetAlarmRinging(false);
        auto decision = policy_.TriggerStop(now_ms);
        policy_.ApplyToFaceBridge(bridge_);
        bridge_.TriggerStop(now_ms);
        Sync(now_ms);
        return decision;
    }

    void SettleFocusDndQuietFace(uint32_t now_ms) {
        in_post_talk_grace_ = false;
        proactive_checkin_hold_ = false;
        alarms_.DismissRinging();
        bridge_.SetAlarmRinging(false);
        policy_.SetUserMode(CrabUserMode::FocusDnd, now_ms);
        policy_.SetSpeechActive(false);
        bridge_.stop_latched = false;
        bridge_.stop_send_needed = false;
        bridge_.has_emotion = false;
        bridge_.ClearExplicitExpression();
        bridge_.device_state = CrabDeviceState::Idle;
        policy_.ApplyToFaceBridge(bridge_);
        Sync(now_ms);
    }

    void OnStatusString(const char* status, uint32_t now_ms) {
        if (!status) return;
        CrabDeviceState prev = bridge_.device_state;
        CrabDeviceState next = prev;
        bool matched = false;

        if (std::strstr(status, "\xE8\x81\x86\xE5\x90\xAC") || CrabStrEqIgnoreCase(status, "listening")) {
            next = CrabDeviceState::Listen;
            matched = true;
        } else if (std::strstr(status, "\xE8\xAF\xB4\xE8\xAF\x9D") || CrabStrEqIgnoreCase(status, "speaking")) {
            next = CrabDeviceState::Talk;
            matched = true;
        } else if (std::strstr(status, "\xE8\xBF\x9E\xE6\x8E\xA5") || std::strstr(status, "\xE6\x80\x9D\xE8\x80\x83") ||
                   CrabStrEqIgnoreCase(status, "connecting") || CrabStrEqIgnoreCase(status, "thinking")) {
            next = CrabDeviceState::Think;
            matched = true;
        } else if (std::strstr(status, "\xE9\x94\x99\xE8\xAF\xAF") || std::strstr(status, "\xE5\xA4\xB1\xE8\xB4\xA5") ||
                   CrabStrEqIgnoreCase(status, "error")) {
            next = CrabDeviceState::Error;
            matched = true;
        } else if (std::strstr(status, "\xE5\xBE\x85\xE5\x91\xBD") || CrabStrEqIgnoreCase(status, "standby") ||
                   CrabStrEqIgnoreCase(status, "idle")) {
            next = CrabDeviceState::Idle;
            matched = true;
        }

        if (!matched) return;

        policy_.SetSpeechActive(next == CrabDeviceState::Talk);
        if (next == CrabDeviceState::Listen || next == CrabDeviceState::Wake) {
            proactive_checkin_hold_ = false;
            policy_.OnUserWakeOrSpeech(now_ms);
        }
        in_post_talk_grace_ = (prev == CrabDeviceState::Talk && next == CrabDeviceState::Idle);
        if (next == CrabDeviceState::Idle) {
            last_idle_enter_ms_ = now_ms;
        }
        policy_.ApplyToFaceBridge(bridge_);
        bridge_.OnDeviceState(next, now_ms);
        Sync(now_ms);
    }

    CrabSfxDispatchPlan OnEmotionString(const char* emotion, uint32_t now_ms) {
        CrabSfxDispatchPlan empty_plan{};
        if (!emotion || !*emotion) return empty_plan;
        if (in_post_talk_grace_ &&
            bridge_.device_state == CrabDeviceState::Idle &&
            CrabStrEqIgnoreCase(emotion, "neutral") &&
            static_cast<uint32_t>(now_ms - last_idle_enter_ms_) <= 250u) {
            return empty_plan;
        }
        if (bridge_.device_state != CrabDeviceState::Idle) {
            in_post_talk_grace_ = false;
        }
        bridge_.OnCloudEmotion(emotion, now_ms);
        Sync(now_ms);
        if (bridge_.has_emotion) {
            return CrabRouteEmotionSfx(policy_, bridge_.emotion_face);
        }
        return empty_plan;
    }

    // Explicit MCP or user-speech expression trigger (strictly FACE_6..29).
    bool SetExplicitExpressionByName(const char* expr_name, uint32_t now_ms, uint32_t hold_ms, CrabFaceId* out_face = nullptr) {
        CrabFaceId resolved = CrabResolveExpressionName(expr_name);
        if (resolved >= FACE_COUNT || static_cast<uint8_t>(resolved) < 6) {
            return false;
        }
        if (!bridge_.SetExplicitExpression(resolved, now_ms, hold_ms)) {
            return false;
        }
        if (out_face) *out_face = resolved;
        Sync(now_ms);
        return true;
    }

    // Direct user-spoken Chinese STT fallback trigger (e.g. "给我做个星星眼", "敲代码表情").
    CrabFaceId OnUserSpeechText(const char* stt_text, uint32_t now_ms, uint32_t hold_ms = 7000u) {
        CrabFaceId matched = CrabMatchUserExpressionSpeech(stt_text);
        if (matched < FACE_COUNT && static_cast<uint8_t>(matched) >= 6) {
            if (bridge_.SetExplicitExpression(matched, now_ms, hold_ms)) {
                Sync(now_ms);
                return matched;
            }
        }
        return FACE_COUNT;
    }

    // Local timer/alarm helpers
    bool ScheduleCountdownTimer(uint32_t delay_sec, const char* label, uint64_t now_ms64, uint32_t* out_id) {
        return alarms_.ScheduleCountdown(delay_sec, label, now_ms64, out_id);
    }

    bool ScheduleWallClockAlarm(int hour, int minute, const char* label,
                                int64_t now_epoch_sec, int local_hour, int local_minute, int local_second,
                                uint32_t* out_id, uint32_t* out_delay_sec) {
        return alarms_.ScheduleWallClock(hour, minute, label,
                                         now_epoch_sec, local_hour, local_minute, local_second,
                                         out_id, out_delay_sec);
    }

    uint32_t CancelAlarm(uint32_t id, uint32_t now_ms) {
        uint32_t n = alarms_.Cancel(id);
        bridge_.SetAlarmRinging(alarms_.IsRinging());
        Sync(now_ms);
        return n;
    }

    void DismissAlarmRinging(uint32_t now_ms) {
        alarms_.DismissRinging();
        bridge_.SetAlarmRinging(false);
        Sync(now_ms);
    }

    CrabAlarmPollResult PollAlarms(uint64_t now_ms64, int64_t now_epoch_sec) {
        auto res = alarms_.Poll(now_ms64, now_epoch_sec);
        bridge_.SetAlarmRinging(res.ringing);
        Sync(static_cast<uint32_t>(now_ms64));
        return res;
    }

    CrabSfxId SetUserMode(CrabUserMode mode, uint32_t now_ms) {
        proactive_checkin_hold_ = false;
        CrabSfxId sfx = policy_.SetUserMode(mode, now_ms);
        policy_.ApplyToFaceBridge(bridge_);
        Sync(now_ms);
        return sfx;
    }

    void UpdateShanghaiTime(uint32_t hour_24, uint32_t minute, uint32_t now_ms) {
        policy_.UpdateShanghaiTime(hour_24, minute);
        policy_.ApplyToFaceBridge(bridge_);
        Sync(now_ms);
    }

    bool PollAndStartProactiveCheckin(uint32_t now_ms) {
        if (!policy_.time_synced()) return false;
        if (alarms_.IsRinging()) return false;
        if (!policy_.PollProactiveCheckin(now_ms, bridge_.device_state)) return false;
        proactive_checkin_hold_ = true;
        bridge_.stop_latched = false;
        bridge_.emotion_face = FACE_CHECKIN;
        bridge_.has_emotion = true;
        bridge_.emotion_hold_until_ms = now_ms + 30000u;
        Sync(now_ms);
        return true;
    }

    void OnAudioPlaybackIdle(uint32_t now_ms) {
        if (policy_.checkin_phase() == CrabCheckinPhase::Playing) {
            policy_.OnCheckinPlaybackFinished(now_ms);
        }
    }

    void Tick(uint32_t now_ms) {
        CrabCheckinPhase before = policy_.checkin_phase();
        policy_.Tick(now_ms);
        CrabCheckinPhase after = policy_.checkin_phase();
        if (proactive_checkin_hold_ &&
            before == CrabCheckinPhase::AwaitingReply &&
            after != CrabCheckinPhase::AwaitingReply) {
            proactive_checkin_hold_ = false;
            bridge_.has_emotion = false;
        }
        policy_.ApplyToFaceBridge(bridge_);
        Sync(now_ms);
    }

    CrabSfxDispatchPlan RouteBootSfx() const {
        return CrabRouteBootSfx(policy_);
    }

    bool Sync(uint32_t now_ms) {
        if (!link_) return false;
        return bridge_.SyncToLink(link_, now_ms);
    }

    CrabCompanionPolicy& policy() { return policy_; }
    const CrabCompanionPolicy& policy() const { return policy_; }
    CrabFaceBridge& bridge() { return bridge_; }
    const CrabFaceBridge& bridge() const { return bridge_; }
    CrabAlarmManager& alarms() { return alarms_; }
    const CrabAlarmManager& alarms() const { return alarms_; }

private:
    cl_link* link_ = nullptr;
    CrabCompanionPolicy policy_;
    CrabFaceBridge bridge_;
    CrabAlarmManager alarms_;
    uint32_t last_idle_enter_ms_ = 0;
    bool in_post_talk_grace_ = false;
    bool proactive_checkin_hold_ = false;
};
