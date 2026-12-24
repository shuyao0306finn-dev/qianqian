#pragma once
#include <stdint.h>
#include "crab_faces.h"
#include "crab_sfx.h"
#include "crab_companion_policy.h"

// ============================================================================
// CrabSfxRouter (A80): Complete 16-SFX scenario & emotion mapping + gating
// strictly aligned with 交互总表 v1.1 (2026-12-07) & R80 single-codec owner.
//
// Rules:
// 1. All 16 CrabSfxId (0..15) have explicit scenario/face mappings.
// 2. FocusDnd entry returns SFX_COUNT (silent — no default confirmation SFX).
// 3. Quiet hours (23:30-08:30 Shanghai or unsynced clock) block boot & proactive SFX.
// 4. Never emits SFX while speech_active or stop_latched (no overlap with TTS or STOP).
// ============================================================================

inline CrabSfxId CrabMapFaceToSfx(CrabFaceId face) {
    switch (face) {
        case FACE_WAKE:     return SFX_WAKE;
        case FACE_LISTEN:   return SFX_LISTEN;
        case FACE_THINK:    return SFX_THINK;
        case FACE_ERROR:    return SFX_ERROR;
        case FACE_HAPPY:    return SFX_HAPPY;
        case FACE_WINK:     return SFX_WINK;
        case FACE_LAUGH:    return SFX_LAUGH;
        case FACE_LOVE:     return SFX_LOVE;
        case FACE_PARTY:    return SFX_PARTY;
        case FACE_CALM:     return SFX_CALM;
        case FACE_SURE:     return SFX_SURE;
        case FACE_SERIOUS:  return SFX_SERIOUS;
        case FACE_CHECKIN:  return SFX_CHECKIN;
        case FACE_TEARY:    return SFX_TEARY;
        case FACE_SURPRISE: return SFX_SURPRISE;
        default:            return SFX_COUNT;  // Silent for IDLE/TALK/FOCUS/SLEEP/CODING/etc.
    }
}

struct CrabSfxDispatchPlan {
    bool should_play = false;
    CrabSfxId sfx_id = SFX_COUNT;
    bool is_proactive = false;
    CrabSfxGateResult gate = CrabSfxGateResult::InvalidId;
};

inline CrabSfxDispatchPlan CrabRouteScenarioSfx(
    const CrabCompanionPolicy& policy,
    CrabSfxId requested_sfx,
    bool is_proactive,
    bool respects_quiet_hours) {
    CrabSfxDispatchPlan plan{};
    plan.sfx_id = requested_sfx;
    plan.is_proactive = is_proactive;

    if (requested_sfx >= SFX_COUNT) {
        plan.gate = CrabSfxGateResult::InvalidId;
        return plan;
    }
    // Unsynced clock safely blocks quiet-hours-sensitive prompts (R80 hardening)
    if (respects_quiet_hours && !policy.time_synced()) {
        plan.gate = CrabSfxGateResult::BlockedQuietHours;
        return plan;
    }
    plan.gate = policy.EvaluateSfxGate(requested_sfx, is_proactive, respects_quiet_hours);
    plan.should_play = (plan.gate == CrabSfxGateResult::Allow);
    return plan;
}

inline CrabSfxDispatchPlan CrabRouteBootSfx(const CrabCompanionPolicy& policy) {
    if (policy.user_mode() == CrabUserMode::FocusDnd) {
        CrabSfxDispatchPlan p{};
        p.sfx_id = SFX_BOOT;
        p.gate = CrabSfxGateResult::BlockedFocusDnd;
        return p;
    }
    return CrabRouteScenarioSfx(policy, SFX_BOOT, false, true);
}

inline CrabSfxDispatchPlan CrabRouteEmotionSfx(const CrabCompanionPolicy& policy, CrabFaceId emotion_face) {
    CrabSfxId sfx = CrabMapFaceToSfx(emotion_face);
    if (sfx >= SFX_COUNT) {
        CrabSfxDispatchPlan p{};
        p.gate = CrabSfxGateResult::InvalidId;
        return p;
    }
    bool respects_quiet = (sfx != SFX_WAKE && sfx != SFX_LISTEN && sfx != SFX_THINK && sfx != SFX_ERROR);
    bool is_proactive = (sfx == SFX_CHECKIN);
    return CrabRouteScenarioSfx(policy, sfx, is_proactive, respects_quiet);
}
