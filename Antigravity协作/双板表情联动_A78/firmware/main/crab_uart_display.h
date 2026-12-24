#pragma once
// Drop-in xiaozhi-esp32 Display adapter for S3 -> S2 UART expression synchronization.
// Intended for inclusion inside xiaozhi's EspBoxBoardLite::GetDisplay() when S3+S2 UART
// link is enabled in a future networked build. Not active in local-only A77 firmware.

#ifdef __has_include
#if __has_include("display/display.h")
#include "display/display.h"
#include "esp_timer.h"
#define CRAB_HAS_XIAOZHI_DISPLAY 1
#endif
#endif

#include "crab_face_bridge.h"

#ifdef CRAB_HAS_XIAOZHI_DISPLAY
class CrabUartDisplay : public NoDisplay {
public:
    explicit CrabUartDisplay(cl_link* link) : link_(link) {}

    void SetEmotion(const char* emotion) override {
        uint32_t now = static_cast<uint32_t>(esp_timer_get_time() / 1000);
        bridge_.OnCloudEmotion(emotion, now);
        bridge_.SyncToLink(link_, now);
    }

    void SetStatus(const char* status) override {
        if (!status) return;
        uint32_t now = static_cast<uint32_t>(esp_timer_get_time() / 1000);
        // Map xiaozhi status strings (English/Chinese) to trusted device states
        if (std::strstr(status, "聆听") || CrabStrEqIgnoreCase(status, "listening")) {
            bridge_.OnDeviceState(CrabDeviceState::Listen, now);
        } else if (std::strstr(status, "说话") || CrabStrEqIgnoreCase(status, "speaking")) {
            bridge_.OnDeviceState(CrabDeviceState::Talk, now);
        } else if (std::strstr(status, "连接") || std::strstr(status, "思考") || CrabStrEqIgnoreCase(status, "connecting")) {
            bridge_.OnDeviceState(CrabDeviceState::Think, now);
        } else if (std::strstr(status, "错误") || std::strstr(status, "失败") || CrabStrEqIgnoreCase(status, "error")) {
            bridge_.OnDeviceState(CrabDeviceState::Error, now);
        } else if (std::strstr(status, "待命") || CrabStrEqIgnoreCase(status, "standby") || CrabStrEqIgnoreCase(status, "idle")) {
            bridge_.OnDeviceState(CrabDeviceState::Idle, now);
        }
        bridge_.SyncToLink(link_, now);
    }

    void OnWakeWordDetected() {
        uint32_t now = static_cast<uint32_t>(esp_timer_get_time() / 1000);
        bridge_.OnDeviceState(CrabDeviceState::Wake, now);
        bridge_.SyncToLink(link_, now);
    }

    void OnStopInterrupt() {
        uint32_t now = static_cast<uint32_t>(esp_timer_get_time() / 1000);
        bridge_.TriggerStop(now);
        bridge_.SyncToLink(link_, now);
    }

    void Tick() {
        uint32_t now = static_cast<uint32_t>(esp_timer_get_time() / 1000);
        bridge_.SyncToLink(link_, now);
    }

    CrabFaceBridge& bridge() { return bridge_; }

private:
    cl_link* link_;
    CrabFaceBridge bridge_;
};
#endif
