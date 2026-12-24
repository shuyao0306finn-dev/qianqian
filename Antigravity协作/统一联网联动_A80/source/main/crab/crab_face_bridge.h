#pragma once
#include <stdint.h>
#include <stddef.h>
#include <cstring>
#include <cctype>
#include "crab_faces.h"
#include "crab_link.h"
#include "crab_expression_matcher.h"

// ============================================================================
// CrabFaceBridge (A81 S3 side): Maps xiaozhi cloud emotions, explicit MCP /
// user-spoken expression triggers, local alarm ringing, and trusted device
// states to 30 CrabFaceId (0..29) and drives S2 OLED via crab_link.
//
// Priority order (highest -> lowest):
// 1. P0 STOP (stop_latched) -> FACE_CALM(12)
// 2. P1 Hardware ERROR -> FACE_ERROR(5)
// 3. Active local alarm ringing -> FACE_CHECKIN(17)
// 4. Device WAKE -> FACE_WAKE(1)
// 5. Explicitly requested expression (6..29) while within hold_ms (not wiped by "neutral")
// 6. Device LISTEN(2) / THINK(3)
// 7. Device TALK -> cloud emotion (6..29) or FACE_TALK(4)
// 8. Device IDLE -> post-talk emotion hold (2.5s) -> quiet_night FACE_SLEEP / FocusDnd FACE_FOCUS / FACE_IDLE
// ============================================================================

enum class CrabDeviceState : uint8_t {
    Idle = 0,
    Wake = 1,
    Listen = 2,
    Think = 3,
    Talk = 4,
    Error = 5,
};

enum class CrabUserMode : uint8_t {
    Companion = 0,
    FocusDnd = 1,
    CareChat = 2,
};

inline bool CrabStrEqIgnoreCase(const char* a, const char* b) {
    if (!a || !b) return false;
    while (*a && *b) {
        unsigned char ca = static_cast<unsigned char>(*a++);
        unsigned char cb = static_cast<unsigned char>(*b++);
        if (std::tolower(ca) != std::tolower(cb)) return false;
    }
    return *a == '\0' && *b == '\0';
}

inline CrabFaceId CrabMapCloudEmotion(const char* emotion) {
    if (!emotion || !*emotion) return FACE_COUNT;
    if (CrabStrEqIgnoreCase(emotion, "neutral")) return FACE_COUNT;
    return CrabResolveExpressionName(emotion);
}

struct CrabFaceBridge {
    CrabDeviceState device_state = CrabDeviceState::Idle;
    CrabUserMode user_mode = CrabUserMode::Companion;
    bool quiet_night = false;
    bool stop_latched = false;
    bool stop_send_needed = false;
    bool alarm_ringing = false;

    bool has_emotion = false;
    CrabFaceId emotion_face = FACE_IDLE;
    uint32_t emotion_hold_until_ms = 0;
    static constexpr uint32_t kPostTalkHoldMs = 2500;

    bool has_explicit_emotion = false;
    CrabFaceId explicit_face = FACE_IDLE;
    uint32_t explicit_until_ms = 0;
    static constexpr uint32_t kDefaultExplicitHoldMs = 6000;

    bool has_sent_face = false;
    uint8_t last_sent_face = CL_FACE_ID_IDLE;

    void ResetLinkSync() {
        has_sent_face = false;
    }

    void SetMode(CrabUserMode mode) {
        user_mode = mode;
    }

    void SetQuietNight(bool quiet) {
        quiet_night = quiet;
    }

    void SetAlarmRinging(bool ringing) {
        alarm_ringing = ringing;
    }

    void ClearExplicitExpression() {
        has_explicit_emotion = false;
        explicit_until_ms = 0;
    }

    // Explicitly requested expression via MCP self.crab.set_expression or direct user phrase.
    // Strictly rejects hardware states 0..5 and P0 stop_latched.
    bool SetExplicitExpression(CrabFaceId face, uint32_t now_ms, uint32_t hold_ms = kDefaultExplicitHoldMs) {
        if (stop_latched) return false;
        if (face >= FACE_COUNT || static_cast<uint8_t>(face) < 6) return false;
        if (hold_ms < 2000u) hold_ms = 2000u;
        if (hold_ms > 15000u) hold_ms = 15000u;
        explicit_face = face;
        has_explicit_emotion = true;
        explicit_until_ms = now_ms + hold_ms;
        // Also populate emotion_face so TALK stays consistent even after explicit window
        emotion_face = face;
        has_emotion = true;
        emotion_hold_until_ms = now_ms + hold_ms;
        return true;
    }

    // Trusted P0 STOP: immediately drops emotions & alarm face, queues CL_STOP via slot 1.
    void TriggerStop(uint32_t now_ms) {
        (void)now_ms;
        stop_latched = true;
        stop_send_needed = true;
        alarm_ringing = false;
        has_emotion = false;
        ClearExplicitExpression();
        device_state = CrabDeviceState::Idle;
    }

    // Trusted hardware / voice-pipeline state update.
    void OnDeviceState(CrabDeviceState next_state, uint32_t now_ms) {
        if (next_state != CrabDeviceState::Idle) {
            stop_latched = false;
        }
        if (next_state == CrabDeviceState::Wake || next_state == CrabDeviceState::Error) {
            has_emotion = false;
            ClearExplicitExpression();
        } else if (device_state == CrabDeviceState::Talk && next_state == CrabDeviceState::Idle && has_emotion) {
            if (!has_explicit_emotion) {
                emotion_hold_until_ms = now_ms + kPostTalkHoldMs;
            }
        } else if (next_state == CrabDeviceState::Listen || next_state == CrabDeviceState::Think) {
            if (!has_explicit_emotion) {
                has_emotion = false;
            }
        }
        device_state = next_state;
    }

    // Untrusted cloud emotion tag from xiaozhi.me / LLM.
    void OnCloudEmotion(const char* emotion, uint32_t now_ms) {
        if (stop_latched) return;
        CrabFaceId mapped = CrabMapCloudEmotion(emotion);
        if (mapped >= FACE_COUNT || static_cast<uint8_t>(mapped) < 6) {
            // Do NOT let boilerplate "neutral" wipe an active explicit expression hold!
            if (has_explicit_emotion && static_cast<int32_t>(now_ms - explicit_until_ms) < 0) {
                return;
            }
            has_emotion = false;
            return;
        }
        emotion_face = mapped;
        has_emotion = true;
        if (device_state == CrabDeviceState::Idle) {
            emotion_hold_until_ms = now_ms + kPostTalkHoldMs;
        }
    }

    CrabFaceId ResolveTargetFace(uint32_t now_ms) {
        if (stop_latched) return FACE_CALM;
        if (device_state == CrabDeviceState::Error) return FACE_ERROR;
        if (alarm_ringing) return FACE_CHECKIN;
        if (device_state == CrabDeviceState::Wake) return FACE_WAKE;

        if (has_explicit_emotion) {
            if (static_cast<int32_t>(now_ms - explicit_until_ms) < 0) {
                return explicit_face;
            }
            ClearExplicitExpression();
        }

        switch (device_state) {
            case CrabDeviceState::Listen: return FACE_LISTEN;
            case CrabDeviceState::Think:  return FACE_THINK;
            case CrabDeviceState::Talk:
                return has_emotion ? emotion_face : FACE_TALK;
            case CrabDeviceState::Idle:
            default:
                if (has_emotion) {
                    if (static_cast<int32_t>(now_ms - emotion_hold_until_ms) < 0) {
                        return emotion_face;
                    }
                    has_emotion = false;
                }
                if (quiet_night) return FACE_SLEEP;
                if (user_mode == CrabUserMode::FocusDnd) return FACE_FOCUS;
                return FACE_IDLE;
        }
    }

    bool SyncToLink(cl_link* link, uint32_t now_ms) {
        if (!link || !link->ready) {
            has_sent_face = false;
            return false;
        }
        if (stop_send_needed) {
            if (cl_request(link, CL_STOP, 0, now_ms)) {
                stop_send_needed = false;
                has_sent_face = true;
                last_sent_face = CL_FACE_ID_CALM;
                return true;
            }
            return false;
        }
        uint8_t target = static_cast<uint8_t>(ResolveTargetFace(now_ms));
        if (has_sent_face && last_sent_face == target) {
            return false;
        }
        if (cl_request(link, CL_FACE_SET, target, now_ms)) {
            has_sent_face = true;
            last_sent_face = target;
            return true;
        }
        return false;
    }
};
