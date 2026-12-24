#pragma once
#include <stdint.h>
#include <stddef.h>
#include <cstring>

#include "crab_link.h"
#include "crab_faces.h"
#include "crab_sfx.h"
#include "crab_face_bridge.h"
#include "crab_companion_policy.h"

// ============================================================================
// CrabCloudCoordinator: Host-testable + ESP32-S3-ready runtime coordinator
// uniting CrabCompanionPolicy + CrabFaceBridge + crab_link UART client.
//
// Solves a key xiaozhi-esp32 integration detail:
//   Application::HandleStateChangedEvent() calls SetStatus("待命") followed
//   immediately by SetEmotion("neutral") on Talk -> Idle transition.
//   Coordinator preserves the 2.5s post-talk emotion hold when receiving the
//   system "neutral" immediately after entering Idle, while still honoring
//   an explicit cloud "neutral" received during Talk!
// ============================================================================

class CrabCloudCoordinator {
public:
    void Init(cl_link* link, uint32_t now_ms, uint32_t rng_seed = 0x51A7BEEFu) {
        link_ = link;
        policy_.Init(now_ms, rng_seed);
        bridge_ = CrabFaceBridge{};
        policy_.ApplyToFaceBridge(bridge_);
        last_idle_enter_ms_ = 0;
        in_post_talk_grace_ = false;
    }

    void OnLinkReady() {
        bridge_.ResetLinkSync();
    }

    void OnLinkSafe() {
        bridge_.ResetLinkSync();
    }

    void OnWakeWordDetected(uint32_t now_ms) {
        in_post_talk_grace_ = false;
        policy_.OnUserWakeOrSpeech(now_ms);
        policy_.SetSpeechActive(false);
        policy_.ApplyToFaceBridge(bridge_);
        bridge_.OnDeviceState(CrabDeviceState::Wake, now_ms);
        Sync(now_ms);
    }

    CrabCompanionDecision OnStopInterrupt(uint32_t now_ms) {
        in_post_talk_grace_ = false;
        auto decision = policy_.TriggerStop(now_ms);
        policy_.ApplyToFaceBridge(bridge_);
        bridge_.TriggerStop(now_ms);
        Sync(now_ms);
        return decision;
    }

    void OnStatusString(const char* status, uint32_t now_ms) {
        if (!status) return;
        CrabDeviceState prev = bridge_.device_state;
        CrabDeviceState next = prev;
        bool matched = false;

        if (std::strstr(status, "聆听") || CrabStrEqIgnoreCase(status, "listening")) {
            next = CrabDeviceState::Listen;
            matched = true;
        } else if (std::strstr(status, "说话") || CrabStrEqIgnoreCase(status, "speaking")) {
            next = CrabDeviceState::Talk;
            matched = true;
        } else if (std::strstr(status, "连接") || std::strstr(status, "思考") ||
                   CrabStrEqIgnoreCase(status, "connecting") || CrabStrEqIgnoreCase(status, "thinking")) {
            next = CrabDeviceState::Think;
            matched = true;
        } else if (std::strstr(status, "错误") || std::strstr(status, "失败") ||
                   CrabStrEqIgnoreCase(status, "error")) {
            next = CrabDeviceState::Error;
            matched = true;
        } else if (std::strstr(status, "待命") || CrabStrEqIgnoreCase(status, "standby") ||
                   CrabStrEqIgnoreCase(status, "idle")) {
            next = CrabDeviceState::Idle;
            matched = true;
        }

        if (!matched) return;

        policy_.SetSpeechActive(next == CrabDeviceState::Talk);
        if (next == CrabDeviceState::Listen || next == CrabDeviceState::Wake) {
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

    void OnEmotionString(const char* emotion, uint32_t now_ms) {
        if (!emotion || !*emotion) return;
        // Preserve 2.5s post-talk emotion hold against xiaozhi's automatic
        // SetEmotion("neutral") emitted immediately on Talk -> Idle transition.
        if (in_post_talk_grace_ &&
            bridge_.device_state == CrabDeviceState::Idle &&
            CrabStrEqIgnoreCase(emotion, "neutral") &&
            static_cast<uint32_t>(now_ms - last_idle_enter_ms_) <= 250u) {
            return;
        }
        if (bridge_.device_state != CrabDeviceState::Idle) {
            in_post_talk_grace_ = false;
        }
        bridge_.OnCloudEmotion(emotion, now_ms);
        Sync(now_ms);
    }

    CrabSfxId SetUserMode(CrabUserMode mode, uint32_t now_ms) {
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

    void Tick(uint32_t now_ms) {
        policy_.Tick(now_ms);
        policy_.ApplyToFaceBridge(bridge_);
        Sync(now_ms);
    }

    bool Sync(uint32_t now_ms) {
        if (!link_) return false;
        return bridge_.SyncToLink(link_, now_ms);
    }

    CrabCompanionPolicy& policy() { return policy_; }
    const CrabCompanionPolicy& policy() const { return policy_; }
    CrabFaceBridge& bridge() { return bridge_; }
    const CrabFaceBridge& bridge() const { return bridge_; }

private:
    cl_link* link_ = nullptr;
    CrabCompanionPolicy policy_;
    CrabFaceBridge bridge_;
    uint32_t last_idle_enter_ms_ = 0;
    bool in_post_talk_grace_ = false;
};
