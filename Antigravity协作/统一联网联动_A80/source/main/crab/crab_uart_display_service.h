#pragma once
#include <mutex>
#include <string>

#include "display/display.h"
#include "crab_cloud_controller.h"

// ============================================================================
// CrabUartDisplayService (A81 Unified ESP32-S3 -> ESP32-S2 UART1 Bridge)
//
// Builds on verified A80-UNIFIED-LINK-1 and adds:
// 1. Local countdown timers & Asia/Shanghai wall-clock alarms (up to 8 active).
// 2. Full 24-expression active triggering via MCP self.crab.set_expression
//    AND direct Chinese STT phrase matching (protected from "neutral" wipe).
// 3. Concise face-change serial telemetry for easy real-hardware verification.
// ============================================================================

class CrabUartDisplayService : public NoDisplay {
public:
    static CrabUartDisplayService& GetInstance();
    static CrabUartDisplayService* GetInstanceIfInitialized();

    void Start();

    // Display overrides invoked by xiaozhi Application
    void SetStatus(const char* status) override;
    void SetEmotion(const char* emotion) override;
    void SetChatMessage(const char* role, const char* content) override;

    // Trusted hardware / voice pipeline hooks
    void OnWakeWordDetected();
    CrabCompanionDecision OnStopInterrupt();
    CrabSfxId SetUserMode(CrabUserMode mode);
    void SettleFocusDndQuietFace();
    CrabSfxDispatchPlan OnEmotionWithSfx(const char* emotion);
    CrabSfxDispatchPlan RouteBootSfx();
    bool PollAndStartProactiveCheckin();
    void OnAudioPlaybackIdle();
    bool ShouldPlayBootPrompt();
    bool IsProactiveAllowed();
    std::string GetCompanionStateJson();

    // A81: Explicit 24-expression control & STT phrase trigger
    std::string SetExplicitExpressionJson(const std::string& expr_name, int hold_seconds);
    void OnUserSpeechText(const std::string& stt_text);

    // A81: Local countdown timer & wall-clock alarm control
    std::string ScheduleTimerJson(int seconds, const std::string& label);
    std::string ScheduleAlarmJson(int hour, int minute, const std::string& label);
    std::string ListAlarmsJson();
    std::string CancelAlarmJson(int id);
    void DismissAlarmRinging();
    CrabAlarmPollResult PollAlarms();

private:
    CrabUartDisplayService() = default;
    static void UartTxCallback(void* user, const uint8_t* p, size_t n);
    static void LinkEventCallback(void* user, int ev, uint16_t seq, uint8_t val);
    static void TickTaskEntry(void* arg);
    void TickLoop();
    void LogFaceChangeLocked(uint32_t now_ms);

    std::mutex mutex_;
    cl_link link_{};
    CrabCloudCoordinator coord_{};
    bool started_ = false;
    uint8_t last_logged_face_ = 0xFF;
};
