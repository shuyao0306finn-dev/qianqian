#pragma once
#include <stdint.h>
#include <stddef.h>
#include "crab_faces.h"
#include "crab_sfx.h"
#include "crab_face_bridge.h"

// ============================================================================
// CrabCompanionPolicy (S3 upper-layer mode, Shanghai quiet hours, proactive
// backoff, P0 stop turn-token invalidation, and SFX/TTS gating).
//
// Strictly aligned with:
//   - 交互总表 v1.1 (2026-12-07)
//   - 协作/56 (三模式、90-120分、10秒回应窗、180分/两次静默退避、去催睡)
//   - 协作/68 & 协作/69 (P0不强归位、BOOT守夜静、DND无默认音效、100ms仅普通提案)
// ============================================================================

enum class CrabCheckinPhase : uint8_t {
    Scheduled = 0,     // Waiting for next due time (90-120 min or 180 min backoff)
    Playing = 1,       // Proactive check-in audio/message currently playing
    AwaitingReply = 2, // 10-second reply window started AFTER playback completed
    BackoffSilent = 3, // Entered after 2 consecutive unanswered check-ins
};

enum class CrabSfxGateResult : uint8_t {
    Allow = 0,
    BlockedQuietHours = 1,
    BlockedFocusDnd = 2,
    BlockedBackoffSilent = 3,
    BlockedStopLatched = 4,
    BlockedSpeechActive = 5,
    InvalidId = 6,
};

struct CrabCompanionDecision {
    bool suppress_speech = false;
    uint32_t sfx_to_tts_gap_ms = 0;  // 0 for P0/stop/urgent; 100ms proposal for normal flow
    uint32_t turn_token = 1;
};

class CrabCompanionPolicy {
public:
    // Time constants aligned with 协作/56 & 交互总表 v1.1
    static constexpr uint32_t kQuietStartMinuteOfDay = 23u * 60u + 30u; // 23:30 Asia/Shanghai
    static constexpr uint32_t kQuietEndMinuteOfDay   = 8u * 60u + 30u;  // 08:30 Asia/Shanghai
    static constexpr uint32_t kCheckinMinMs          = 90u * 60u * 1000u;
    static constexpr uint32_t kCheckinMaxMs          = 120u * 60u * 1000u;
    static constexpr uint32_t kReplyWindowMs         = 10u * 1000u;
    static constexpr uint32_t kFirstMissBackoffMs    = 180u * 60u * 1000u;
    static constexpr uint32_t kNormalSfxToTtsGapMs   = 100u;

    void Init(uint32_t now_ms, uint32_t rng_seed = 0x51A7BEEFu) {
        user_mode_ = CrabUserMode::Companion;
        quiet_hours_active_ = false;
        manual_quiet_override_ = false;
        time_synced_ = false;
        stop_latched_ = false;
        speech_active_ = false;
        turn_token_ = 1;
        unanswered_count_ = 0;
        checkin_phase_ = CrabCheckinPhase::Scheduled;
        rng_ = rng_seed ? rng_seed : 0x51A7BEEFu;
        next_checkin_due_ms_ = now_ms + NextIntervalMs();
        reply_deadline_ms_ = 0;
    }

    // Pure helper: Shanghai local clock [23:30, 08:30)
    static bool IsMinuteInQuietHours(uint32_t hour_24, uint32_t minute) {
        if (hour_24 >= 24u || minute >= 60u) return false;
        uint32_t m = hour_24 * 60u + minute;
        return (m >= kQuietStartMinuteOfDay) || (m < kQuietEndMinuteOfDay);
    }

    // Update from NTP/server Asia/Shanghai local time.
    void UpdateShanghaiTime(uint32_t hour_24, uint32_t minute) {
        time_synced_ = true;
        if (!manual_quiet_override_) {
            quiet_hours_active_ = IsMinuteInQuietHours(hour_24, minute);
        }
    }

    // Manual override (for bench testing or user explicit night quiet toggle).
    void SetManualQuietHours(bool enabled, bool active_value) {
        manual_quiet_override_ = enabled;
        if (enabled) {
            quiet_hours_active_ = active_value;
        }
    }

    // Switch among strict 3 user modes (never alters quiet_hours gating state).
    // Clears transient stop_latched_ while preserving monotonic turn_token_ invalidation.
    // Returns SFX to play on mode switch: SCN_16 FocusDnd returns SFX_COUNT (silent!).
    CrabSfxId SetUserMode(CrabUserMode next_mode, uint32_t now_ms) {
        user_mode_ = next_mode;
        stop_latched_ = false;
        if (next_mode == CrabUserMode::Companion) {
            if (checkin_phase_ == CrabCheckinPhase::Scheduled &&
                static_cast<int32_t>(now_ms - next_checkin_due_ms_) >= 0) {
                next_checkin_due_ms_ = now_ms + NextIntervalMs();
            }
            return quiet_hours_active_ ? SFX_COUNT : SFX_SURE;
        }
        if (next_mode == CrabUserMode::FocusDnd) {
            // Cancel any in-flight proactive check-in; NO default entry SFX (协作/68 & 69)
            if (checkin_phase_ == CrabCheckinPhase::Playing ||
                checkin_phase_ == CrabCheckinPhase::AwaitingReply) {
                checkin_phase_ = CrabCheckinPhase::Scheduled;
            }
            return SFX_COUNT;
        }
        // CareChat
        return quiet_hours_active_ ? SFX_COUNT : SFX_CALM;
    }

    // P0 STOP: immediately invalidates current turn token, suppresses speech,
    // inserts ZERO artificial delay, cancels pending proactive check-in.
    CrabCompanionDecision TriggerStop(uint32_t now_ms) {
        (void)now_ms;
        if (++turn_token_ == 0) turn_token_ = 1;
        stop_latched_ = true;
        speech_active_ = false;
        if (checkin_phase_ == CrabCheckinPhase::Playing ||
            checkin_phase_ == CrabCheckinPhase::AwaitingReply) {
            checkin_phase_ = CrabCheckinPhase::Scheduled;
        }
        CrabCompanionDecision d;
        d.suppress_speech = true;
        d.sfx_to_tts_gap_ms = 0;
        d.turn_token = turn_token_;
        return d;
    }

    // Trusted user wake / voice interaction:
    // - Clears stop_latched and backoff_silent; resets unanswered_count.
    // - Crucially: does_not_exit_focus_dnd = true (SCN_02_WAKE rule!).
    CrabCompanionDecision OnUserWakeOrSpeech(uint32_t now_ms) {
        if (++turn_token_ == 0) turn_token_ = 1;
        stop_latched_ = false;
        unanswered_count_ = 0;
        checkin_phase_ = CrabCheckinPhase::Scheduled;
        next_checkin_due_ms_ = now_ms + NextIntervalMs();

        CrabCompanionDecision d;
        d.suppress_speech = false;
        d.sfx_to_tts_gap_ms = kNormalSfxToTtsGapMs;
        d.turn_token = turn_token_;
        return d;
    }

    void SetSpeechActive(bool active) {
        speech_active_ = active;
    }

    // Check if proactive audio / check-in is currently permitted (drives AudioService::SetProactiveAllowed).
    bool IsProactiveAllowed(CrabDeviceState dev_state) const {
        if (user_mode_ != CrabUserMode::Companion) return false;
        if (quiet_hours_active_) return false;
        if (stop_latched_ || speech_active_) return false;
        if (checkin_phase_ == CrabCheckinPhase::BackoffSilent) return false;
        if (dev_state != CrabDeviceState::Idle) return false;
        return true;
    }

    // Poll whether a proactive check-in should fire right now.
    bool PollProactiveCheckin(uint32_t now_ms, CrabDeviceState dev_state) {
        if (!IsProactiveAllowed(dev_state)) return false;
        if (checkin_phase_ != CrabCheckinPhase::Scheduled) return false;
        if (static_cast<int32_t>(now_ms - next_checkin_due_ms_) < 0) return false;
        checkin_phase_ = CrabCheckinPhase::Playing;
        return true;
    }

    // MUST be called only AFTER the check-in prompt finishes actual playback (协作/56).
    void OnCheckinPlaybackFinished(uint32_t now_ms) {
        if (checkin_phase_ != CrabCheckinPhase::Playing) return;
        checkin_phase_ = CrabCheckinPhase::AwaitingReply;
        reply_deadline_ms_ = now_ms + kReplyWindowMs;
    }

    // Periodic tick to expire the 10s post-playback reply window and advance backoff.
    void Tick(uint32_t now_ms) {
        if (checkin_phase_ == CrabCheckinPhase::AwaitingReply) {
            if (static_cast<int32_t>(now_ms - reply_deadline_ms_) >= 0) {
                unanswered_count_++;
                if (unanswered_count_ >= 2) {
                    checkin_phase_ = CrabCheckinPhase::BackoffSilent;
                } else {
                    checkin_phase_ = CrabCheckinPhase::Scheduled;
                    next_checkin_due_ms_ = now_ms + kFirstMissBackoffMs;
                }
            }
        }
    }

    // Evaluate whether a specific SFX may play under v1.1 gating rules.
    CrabSfxGateResult EvaluateSfxGate(CrabSfxId sfx_id, bool is_proactive, bool respects_quiet_hours) const {
        if (sfx_id >= SFX_COUNT) return CrabSfxGateResult::InvalidId;
        if (stop_latched_) return CrabSfxGateResult::BlockedStopLatched;
        if (speech_active_) return CrabSfxGateResult::BlockedSpeechActive;
        if (respects_quiet_hours && quiet_hours_active_) {
            return CrabSfxGateResult::BlockedQuietHours;
        }
        if (is_proactive) {
            if (user_mode_ == CrabUserMode::FocusDnd || user_mode_ != CrabUserMode::Companion) {
                return CrabSfxGateResult::BlockedFocusDnd;
            }
            if (quiet_hours_active_) return CrabSfxGateResult::BlockedQuietHours;
            if (checkin_phase_ == CrabCheckinPhase::BackoffSilent) {
                return CrabSfxGateResult::BlockedBackoffSilent;
            }
        }
        return CrabSfxGateResult::Allow;
    }

    // Boot prompt gating: SCN_01_BOOT strictly respects Shanghai 23:30-08:30 quiet hours.
    bool ShouldPlayBootPrompt() const {
        return !quiet_hours_active_ && !stop_latched_;
    }

    // Verify whether a delayed async audio/emotion callback still belongs to the active turn.
    bool IsTurnTokenCurrent(uint32_t token) const {
        return token != 0 && token == turn_token_ && !stop_latched_;
    }

    static uint32_t RecommendedSfxToTtsGapMs(bool is_urgent_or_stop) {
        return is_urgent_or_stop ? 0u : kNormalSfxToTtsGapMs;
    }

    // Synchronize policy state into CrabFaceBridge (mode + quiet_night).
    void ApplyToFaceBridge(CrabFaceBridge& bridge) const {
        bridge.SetMode(user_mode_);
        bridge.SetQuietNight(quiet_hours_active_);
    }

    // Inspection getters (fact_gate compliant)
    CrabUserMode user_mode() const { return user_mode_; }
    bool quiet_hours_active() const { return quiet_hours_active_; }
    bool time_synced() const { return time_synced_; }
    bool stop_latched() const { return stop_latched_; }
    bool backoff_silent() const { return checkin_phase_ == CrabCheckinPhase::BackoffSilent; }
    CrabCheckinPhase checkin_phase() const { return checkin_phase_; }
    uint8_t unanswered_count() const { return unanswered_count_; }
    uint32_t turn_token() const { return turn_token_; }
    uint32_t next_checkin_due_ms() const { return next_checkin_due_ms_; }

private:
    uint32_t NextIntervalMs() {
        rng_ = rng_ * 1664525u + 1013904223u;
        uint32_t span = kCheckinMaxMs - kCheckinMinMs;
        return kCheckinMinMs + (span ? (rng_ % (span + 1u)) : 0u);
    }

    CrabUserMode user_mode_ = CrabUserMode::Companion;
    bool quiet_hours_active_ = false;
    bool manual_quiet_override_ = false;
    bool time_synced_ = false;
    bool stop_latched_ = false;
    bool speech_active_ = false;
    uint32_t turn_token_ = 1;
    uint8_t unanswered_count_ = 0;
    CrabCheckinPhase checkin_phase_ = CrabCheckinPhase::Scheduled;
    uint32_t next_checkin_due_ms_ = 0;
    uint32_t reply_deadline_ms_ = 0;
    uint32_t rng_ = 0x51A7BEEFu;
};
