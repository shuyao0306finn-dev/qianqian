#pragma once
#include <stdint.h>
#include <stddef.h>
#include <cstring>
#include <cctype>
#include "crab_faces.h"
#include "crab_link.h"

// ============================================================================
// CrabFaceBridge (S3 side): Maps xiaozhi cloud emotions + trusted device states
// to 30 CrabFaceId (0..29) and drives S2 OLED via crab_link (CL_FACE_SET / CL_STOP).
//
// Rules enforced (协作/51, L05, 交互总表 v1.1):
// 1. Trusted hardware states (P0 STOP, P1 ERROR, P2 WAKE/LISTEN/THINK) ALWAYS
//    override LLM emotion tags.
// 2. LLM emotion strings can NEVER forge device states 0..5 (IDLE..ERROR).
// 3. During TALK, a valid LLM emotion (6..29) is shown on screen; if none or
//    "neutral", FACE_TALK (4) is shown. After TALK finishes, the emotion holds
//    briefly (default 2500ms) before returning to mode-appropriate idle.
// 4. Deduplicates consecutive identical face_id sends; coalesces pending sends
//    while crab_link slot 0 is busy; P0 STOP preempts immediately via slot 1.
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

// Map xiaozhi.me / xiaozhi-esp32 cloud emotion strings (and FACE_6..29 names) to
// CrabFaceId. Returns FACE_COUNT (invalid / neutral) if unrecognized or if an
// untrusted emotion tries to forge device states 0..5.
inline CrabFaceId CrabMapCloudEmotion(const char* emotion) {
    if (!emotion || !*emotion) return FACE_COUNT;

    // Official xiaozhi-esp32 21 standard emotion tags
    if (CrabStrEqIgnoreCase(emotion, "neutral"))     return FACE_COUNT; // Let device state decide (FACE_TALK / mode idle)
    if (CrabStrEqIgnoreCase(emotion, "happy"))       return FACE_HAPPY;
    if (CrabStrEqIgnoreCase(emotion, "laughing"))    return FACE_LAUGH;
    if (CrabStrEqIgnoreCase(emotion, "funny"))       return FACE_PLAYFUL;
    if (CrabStrEqIgnoreCase(emotion, "sad"))         return FACE_TEARY;
    if (CrabStrEqIgnoreCase(emotion, "angry"))       return FACE_ANGRY;
    if (CrabStrEqIgnoreCase(emotion, "crying"))      return FACE_CRY;
    if (CrabStrEqIgnoreCase(emotion, "loving"))      return FACE_LOVE;
    if (CrabStrEqIgnoreCase(emotion, "embarrassed")) return FACE_SHY;
    if (CrabStrEqIgnoreCase(emotion, "surprised"))   return FACE_SURPRISE;
    if (CrabStrEqIgnoreCase(emotion, "shocked"))     return FACE_DIZZY;
    if (CrabStrEqIgnoreCase(emotion, "thinking"))    return FACE_CURIOUS; // Do NOT forge device state FACE_THINK(3)
    if (CrabStrEqIgnoreCase(emotion, "winking"))     return FACE_WINK;
    if (CrabStrEqIgnoreCase(emotion, "cool"))        return FACE_SURE;
    if (CrabStrEqIgnoreCase(emotion, "relaxed"))     return FACE_COFFEE;
    if (CrabStrEqIgnoreCase(emotion, "delicious"))   return FACE_STARRY;
    if (CrabStrEqIgnoreCase(emotion, "kissy"))       return FACE_LOVE;
    if (CrabStrEqIgnoreCase(emotion, "confident"))   return FACE_SURE;
    if (CrabStrEqIgnoreCase(emotion, "sleepy"))      return FACE_SLEEP;
    if (CrabStrEqIgnoreCase(emotion, "silly"))       return FACE_PLAYFUL;
    if (CrabStrEqIgnoreCase(emotion, "confused"))    return FACE_SWEAT;

    // Extended Qianqian / L05 emotion names (strictly 6..29 only; 0..5 rejected!)
    if (CrabStrEqIgnoreCase(emotion, "FACE_HAPPY")    || CrabStrEqIgnoreCase(emotion, "starry"))   return CrabStrEqIgnoreCase(emotion, "starry") ? FACE_STARRY : FACE_HAPPY;
    if (CrabStrEqIgnoreCase(emotion, "FACE_WINK")     || CrabStrEqIgnoreCase(emotion, "wink"))     return FACE_WINK;
    if (CrabStrEqIgnoreCase(emotion, "FACE_LAUGH")    || CrabStrEqIgnoreCase(emotion, "laugh"))    return FACE_LAUGH;
    if (CrabStrEqIgnoreCase(emotion, "FACE_LOVE")     || CrabStrEqIgnoreCase(emotion, "love"))     return FACE_LOVE;
    if (CrabStrEqIgnoreCase(emotion, "FACE_STARRY"))                                                return FACE_STARRY;
    if (CrabStrEqIgnoreCase(emotion, "FACE_PLAYFUL")  || CrabStrEqIgnoreCase(emotion, "playful"))  return FACE_PLAYFUL;
    if (CrabStrEqIgnoreCase(emotion, "FACE_CALM")     || CrabStrEqIgnoreCase(emotion, "calm"))     return FACE_CALM;
    if (CrabStrEqIgnoreCase(emotion, "FACE_FOCUS")    || CrabStrEqIgnoreCase(emotion, "focus"))    return FACE_FOCUS;
    if (CrabStrEqIgnoreCase(emotion, "FACE_SURE")     || CrabStrEqIgnoreCase(emotion, "sure"))     return FACE_SURE;
    if (CrabStrEqIgnoreCase(emotion, "FACE_SERIOUS")  || CrabStrEqIgnoreCase(emotion, "serious"))  return FACE_SERIOUS;
    if (CrabStrEqIgnoreCase(emotion, "FACE_CURIOUS")  || CrabStrEqIgnoreCase(emotion, "curious"))  return FACE_CURIOUS;
    if (CrabStrEqIgnoreCase(emotion, "FACE_CHECKIN")  || CrabStrEqIgnoreCase(emotion, "checkin"))  return FACE_CHECKIN;
    if (CrabStrEqIgnoreCase(emotion, "FACE_SURPRISE") || CrabStrEqIgnoreCase(emotion, "surprise")) return FACE_SURPRISE;
    if (CrabStrEqIgnoreCase(emotion, "FACE_SHY")      || CrabStrEqIgnoreCase(emotion, "shy"))      return FACE_SHY;
    if (CrabStrEqIgnoreCase(emotion, "FACE_ANGRY"))                                                 return FACE_ANGRY;
    if (CrabStrEqIgnoreCase(emotion, "FACE_COMFORT")  || CrabStrEqIgnoreCase(emotion, "comfort"))  return FACE_COMFORT;
    if (CrabStrEqIgnoreCase(emotion, "FACE_SLEEP")    || CrabStrEqIgnoreCase(emotion, "sleep"))    return FACE_SLEEP;
    if (CrabStrEqIgnoreCase(emotion, "FACE_PARTY")    || CrabStrEqIgnoreCase(emotion, "party"))    return FACE_PARTY;
    if (CrabStrEqIgnoreCase(emotion, "FACE_TEARY")    || CrabStrEqIgnoreCase(emotion, "teary"))    return FACE_TEARY;
    if (CrabStrEqIgnoreCase(emotion, "FACE_CRY")      || CrabStrEqIgnoreCase(emotion, "cry"))      return FACE_CRY;
    if (CrabStrEqIgnoreCase(emotion, "FACE_SWEAT")    || CrabStrEqIgnoreCase(emotion, "sweat"))    return FACE_SWEAT;
    if (CrabStrEqIgnoreCase(emotion, "FACE_DIZZY")    || CrabStrEqIgnoreCase(emotion, "dizzy"))    return FACE_DIZZY;
    if (CrabStrEqIgnoreCase(emotion, "FACE_CODING")   || CrabStrEqIgnoreCase(emotion, "coding"))   return FACE_CODING;
    if (CrabStrEqIgnoreCase(emotion, "FACE_COFFEE")   || CrabStrEqIgnoreCase(emotion, "coffee"))   return FACE_COFFEE;

    return FACE_COUNT;
}

struct CrabFaceBridge {
    CrabDeviceState device_state = CrabDeviceState::Idle;
    CrabUserMode user_mode = CrabUserMode::Companion;
    bool quiet_night = false;
    bool stop_latched = false;
    bool stop_send_needed = false;

    bool has_emotion = false;
    CrabFaceId emotion_face = FACE_IDLE;
    uint32_t emotion_hold_until_ms = 0;
    static constexpr uint32_t kPostTalkHoldMs = 2500;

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

    // Trusted P0 STOP: immediately drops emotion, marks stop_send_needed so CL_STOP preempts via slot 1.
    void TriggerStop(uint32_t now_ms) {
        (void)now_ms;
        stop_latched = true;
        stop_send_needed = true;
        has_emotion = false;
        device_state = CrabDeviceState::Idle;
    }

    // Trusted hardware / voice-pipeline state update.
    void OnDeviceState(CrabDeviceState next_state, uint32_t now_ms) {
        if (next_state != CrabDeviceState::Idle) {
            stop_latched = false;
        }
        if (device_state == CrabDeviceState::Talk && next_state == CrabDeviceState::Idle && has_emotion) {
            emotion_hold_until_ms = now_ms + kPostTalkHoldMs;
        } else if (next_state == CrabDeviceState::Listen || next_state == CrabDeviceState::Wake ||
                   next_state == CrabDeviceState::Think || next_state == CrabDeviceState::Error) {
            // New user turn or hardware error clears stale prior-turn emotion.
            has_emotion = false;
        }
        device_state = next_state;
    }

    // Untrusted cloud emotion tag from xiaozhi.me / LLM.
    void OnCloudEmotion(const char* emotion, uint32_t now_ms) {
        if (stop_latched) return; // P0 stop blocks late emotion packets from cancelled turn
        CrabFaceId mapped = CrabMapCloudEmotion(emotion);
        if (mapped >= FACE_COUNT || static_cast<uint8_t>(mapped) < 6) {
            // Neutral or invalid or forged device state (0..5) -> clear emotion override
            has_emotion = false;
            return;
        }
        emotion_face = mapped;
        has_emotion = true;
        if (device_state == CrabDeviceState::Idle) {
            emotion_hold_until_ms = now_ms + kPostTalkHoldMs;
        }
    }

    // Compute desired face_id (0..29) according to v1.1 priority stack.
    CrabFaceId ResolveTargetFace(uint32_t now_ms) {
        if (stop_latched) return FACE_CALM;
        switch (device_state) {
            case CrabDeviceState::Error:  return FACE_ERROR;
            case CrabDeviceState::Wake:   return FACE_WAKE;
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

    // Drive crab_link client: sends CL_STOP immediately (slot 1) or coalesced CL_FACE_SET (slot 0).
    // Returns true if a frame was queued to cl_request.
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
