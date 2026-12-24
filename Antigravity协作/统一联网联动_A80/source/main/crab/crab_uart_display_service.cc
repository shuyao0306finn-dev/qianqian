#include "crab_uart_display_service.h"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>

#include <driver/uart.h>
#include <esp_log.h>
#include <esp_random.h>
#include <esp_timer.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

#define TAG "CrabUartDisplay"

namespace {

constexpr int kCrabUartTxPin = 9;
constexpr int kCrabUartRxPin = 10;

inline uint64_t NowMs64() {
    return static_cast<uint64_t>(esp_timer_get_time() / 1000ULL);
}

inline uint32_t NowMs() {
    return static_cast<uint32_t>(NowMs64());
}

const char* ModeToString(CrabUserMode mode) {
    switch (mode) {
        case CrabUserMode::FocusDnd: return "focus_dnd";
        case CrabUserMode::CareChat: return "care_chat";
        case CrabUserMode::Companion:
        default: return "companion";
    }
}

CrabUartDisplayService* g_instance_ptr = nullptr;

}  // namespace

CrabUartDisplayService& CrabUartDisplayService::GetInstance() {
    static CrabUartDisplayService instance;
    static const bool started = (instance.Start(), true);
    (void)started;
    return instance;
}

CrabUartDisplayService* CrabUartDisplayService::GetInstanceIfInitialized() {
    return g_instance_ptr;
}

void CrabUartDisplayService::Start() {
    std::lock_guard<std::mutex> lock(mutex_);
    if (started_) return;

    setenv("TZ", "CST-8", 1);
    tzset();

    uart_config_t config = {};
    config.baud_rate = 115200;
    config.data_bits = UART_DATA_8_BITS;
    config.parity = UART_PARITY_DISABLE;
    config.stop_bits = UART_STOP_BITS_1;
    config.flow_ctrl = UART_HW_FLOWCTRL_DISABLE;
    config.source_clk = UART_SCLK_DEFAULT;

    ESP_ERROR_CHECK(uart_param_config(UART_NUM_1, &config));
    ESP_ERROR_CHECK(uart_set_pin(UART_NUM_1, kCrabUartTxPin, kCrabUartRxPin,
                                 UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE));
    ESP_ERROR_CHECK(uart_driver_install(UART_NUM_1, 1024, 512, 0, nullptr, 0));

    uint32_t now = NowMs();
    cl_init(&link_, true, esp_random(), UartTxCallback, LinkEventCallback, this);
    coord_.Init(&link_, now, esp_random());

    started_ = true;
    g_instance_ptr = this;

    ESP_ERROR_CHECK(xTaskCreate(TickTaskEntry, "crab_uart_tick", 4096, this, 3, nullptr) == pdPASS
                        ? ESP_OK
                        : ESP_ERR_NO_MEM);
    ESP_LOGI(TAG, "A81-CRAB-TOOLS-1 CrabUartDisplay ready uart1_tx=%d uart1_rx=%d tz=CST-8",
             kCrabUartTxPin, kCrabUartRxPin);
}

void CrabUartDisplayService::UartTxCallback(void* user, const uint8_t* p, size_t n) {
    (void)user;
    int written = uart_write_bytes(UART_NUM_1, p, n);
    if (written != static_cast<int>(n)) {
        ESP_LOGW(TAG, "UART1 short write %d/%u", written, static_cast<unsigned>(n));
    }
}

void CrabUartDisplayService::LinkEventCallback(void* user, int ev, uint16_t seq, uint8_t val) {
    auto* self = static_cast<CrabUartDisplayService*>(user);
    if (!self) return;
    if (ev == CL_EV_READY) {
        self->coord_.OnLinkReady();
        ESP_LOGI(TAG, "S2 link ready session=%lu", static_cast<unsigned long>(self->link_.session));
    } else if (ev == CL_EV_SAFE) {
        self->coord_.OnLinkSafe();
        ESP_LOGW(TAG, "S2 link safe reason=%u", val);
    } else if (ev == CL_EV_ERROR) {
        ESP_LOGW(TAG, "S2 link err seq=%u code=%u", seq, val);
    }
}

void CrabUartDisplayService::LogFaceChangeLocked(uint32_t now_ms) {
    CrabFaceId face = coord_.bridge().ResolveTargetFace(now_ms);
    uint8_t fid = static_cast<uint8_t>(face);
    if (fid != last_logged_face_) {
        last_logged_face_ = fid;
        ESP_LOGI(TAG, "Face -> %u (%s) s2_ready=%d",
                 static_cast<unsigned>(fid), CrabFaceIdName(face), link_.ready ? 1 : 0);
    }
}

void CrabUartDisplayService::TickTaskEntry(void* arg) {
    static_cast<CrabUartDisplayService*>(arg)->TickLoop();
}

void CrabUartDisplayService::TickLoop() {
    uint8_t rx_buf[128];
    uint32_t last_clock_sync_ms = 0;

    while (true) {
        int n = uart_read_bytes(UART_NUM_1, rx_buf, sizeof(rx_buf), 0);
        uint32_t now = NowMs();

        {
            std::lock_guard<std::mutex> lock(mutex_);
            if (n > 0) {
                cl_feed(&link_, rx_buf, static_cast<size_t>(n), now);
            }
            cl_tick(&link_, now);

            if (static_cast<uint32_t>(now - last_clock_sync_ms) >= 5000u) {
                last_clock_sync_ms = now;
                time_t epoch_now = 0;
                time(&epoch_now);
                struct tm local_tm = {};
                localtime_r(&epoch_now, &local_tm);
                if (local_tm.tm_year + 1900 >= 2025) {
                    coord_.UpdateShanghaiTime(static_cast<uint32_t>(local_tm.tm_hour),
                                              static_cast<uint32_t>(local_tm.tm_min), now);
                }
            }

            coord_.Tick(now);
            LogFaceChangeLocked(now);
        }

        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

void CrabUartDisplayService::SetStatus(const char* status) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (status && (!std::strcmp(status, "listening") || !std::strcmp(status, "thinking") ||
                   !std::strcmp(status, "speaking") || !std::strcmp(status, "idle"))) {
        uint32_t now = NowMs();
        coord_.OnStatusString(status, now);
        LogFaceChangeLocked(now);
    }
}

void CrabUartDisplayService::SetEmotion(const char* emotion) {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    coord_.OnEmotionString(emotion, now);
    LogFaceChangeLocked(now);
}

void CrabUartDisplayService::SetChatMessage(const char* role, const char* content) {
    if (!role || !content || !*content) return;
    if (std::strcmp(role, "assistant") == 0) {
        std::string sanitized = CrabSanitizeSpokenText(content, false);
        ESP_LOGI(TAG, "Assistant sanitized: %s", sanitized.c_str());
    }
}

void CrabUartDisplayService::OnWakeWordDetected() {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    coord_.OnWakeWordDetected(now);
    LogFaceChangeLocked(now);
}

CrabCompanionDecision CrabUartDisplayService::OnStopInterrupt() {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    auto d = coord_.OnStopInterrupt(now);
    LogFaceChangeLocked(now);
    return d;
}

CrabSfxId CrabUartDisplayService::SetUserMode(CrabUserMode mode) {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    auto sfx = coord_.SetUserMode(mode, now);
    LogFaceChangeLocked(now);
    return sfx;
}

void CrabUartDisplayService::SettleFocusDndQuietFace() {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    coord_.SettleFocusDndQuietFace(now);
    LogFaceChangeLocked(now);
}

CrabSfxDispatchPlan CrabUartDisplayService::OnEmotionWithSfx(const char* emotion) {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    auto plan = coord_.OnEmotionString(emotion, now);
    LogFaceChangeLocked(now);
    return plan;
}

CrabSfxDispatchPlan CrabUartDisplayService::RouteBootSfx() {
    std::lock_guard<std::mutex> lock(mutex_);
    return coord_.RouteBootSfx();
}

bool CrabUartDisplayService::PollAndStartProactiveCheckin() {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    bool started = coord_.PollAndStartProactiveCheckin(now);
    if (started) LogFaceChangeLocked(now);
    return started;
}

void CrabUartDisplayService::OnAudioPlaybackIdle() {
    std::lock_guard<std::mutex> lock(mutex_);
    coord_.OnAudioPlaybackIdle(NowMs());
}

bool CrabUartDisplayService::ShouldPlayBootPrompt() {
    std::lock_guard<std::mutex> lock(mutex_);
    return coord_.RouteBootSfx().should_play;
}

bool CrabUartDisplayService::IsProactiveAllowed() {
    std::lock_guard<std::mutex> lock(mutex_);
    return coord_.policy().IsProactiveAllowed(coord_.bridge().device_state);
}

std::string CrabUartDisplayService::SetExplicitExpressionJson(const std::string& expr_name, int hold_seconds) {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    uint32_t hold_ms = static_cast<uint32_t>(hold_seconds < 2 ? 2 : (hold_seconds > 15 ? 15 : hold_seconds)) * 1000u;
    CrabFaceId face = FACE_COUNT;
    bool ok = coord_.SetExplicitExpressionByName(expr_name.c_str(), now, hold_ms, &face);
    if (ok) {
        ESP_LOGI(TAG, "MCP set_expression -> %u (%s) hold=%lus",
                 static_cast<unsigned>(face), CrabFaceIdName(face), static_cast<unsigned long>(hold_ms / 1000u));
        LogFaceChangeLocked(now);
        char buf[160];
        std::snprintf(buf, sizeof(buf),
                      "{\"ok\":true,\"face_id\":%u,\"face_name\":\"%s\",\"hold_seconds\":%lu}",
                      static_cast<unsigned>(face), CrabFaceIdName(face), static_cast<unsigned long>(hold_ms / 1000u));
        return std::string(buf);
    }
    return "{\"ok\":false,\"error\":\"unsupported_expression_or_reserved_device_state\"}";
}

void CrabUartDisplayService::OnUserSpeechText(const std::string& stt_text) {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    CrabFaceId matched = coord_.OnUserSpeechText(stt_text.c_str(), now, 7000u);
    if (matched < FACE_COUNT) {
        ESP_LOGI(TAG, "STT expression trigger -> %u (%s)",
                 static_cast<unsigned>(matched), CrabFaceIdName(matched));
        LogFaceChangeLocked(now);
    }
}

std::string CrabUartDisplayService::ScheduleTimerJson(int seconds, const std::string& label) {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t id = 0;
    uint64_t now64 = NowMs64();
    if (seconds < static_cast<int>(CrabAlarmManager::kMinDelaySec) ||
        seconds > static_cast<int>(CrabAlarmManager::kMaxDelaySec)) {
        return "{\"ok\":false,\"error\":\"seconds_out_of_range_5_to_86400\"}";
    }
    bool ok = coord_.ScheduleCountdownTimer(static_cast<uint32_t>(seconds), label.c_str(), now64, &id);
    if (!ok) {
        return "{\"ok\":false,\"error\":\"alarm_slots_full_max_8\"}";
    }
    ESP_LOGI(TAG, "MCP set_timer id=%lu seconds=%d label=%s",
             static_cast<unsigned long>(id), seconds, label.c_str());
    char buf[180];
    std::snprintf(buf, sizeof(buf),
                  "{\"ok\":true,\"id\":%lu,\"type\":\"timer\",\"delay_seconds\":%d,\"active_count\":%lu}",
                  static_cast<unsigned long>(id), seconds, static_cast<unsigned long>(coord_.alarms().ActiveCount()));
    return std::string(buf);
}

std::string CrabUartDisplayService::ScheduleAlarmJson(int hour, int minute, const std::string& label) {
    std::lock_guard<std::mutex> lock(mutex_);
    time_t epoch_now = 0;
    time(&epoch_now);
    struct tm local_tm = {};
    localtime_r(&epoch_now, &local_tm);
    if (local_tm.tm_year + 1900 < 2025) {
        return "{\"ok\":false,\"error\":\"wall_clock_not_synced_use_set_timer_instead\"}";
    }
    uint32_t id = 0;
    uint32_t delay_sec = 0;
    bool ok = coord_.ScheduleWallClockAlarm(
        hour, minute, label.c_str(),
        static_cast<int64_t>(epoch_now),
        local_tm.tm_hour, local_tm.tm_min, local_tm.tm_sec,
        &id, &delay_sec);
    if (!ok) {
        return "{\"ok\":false,\"error\":\"invalid_time_or_alarm_slots_full\"}";
    }
    ESP_LOGI(TAG, "MCP set_alarm id=%lu time=%02d:%02d delay_sec=%lu label=%s",
             static_cast<unsigned long>(id), hour, minute, static_cast<unsigned long>(delay_sec), label.c_str());
    char buf[200];
    std::snprintf(buf, sizeof(buf),
                  "{\"ok\":true,\"id\":%lu,\"type\":\"alarm\",\"time\":\"%02d:%02d\",\"delay_seconds\":%lu,\"active_count\":%lu}",
                  static_cast<unsigned long>(id), hour, minute, static_cast<unsigned long>(delay_sec),
                  static_cast<unsigned long>(coord_.alarms().ActiveCount()));
    return std::string(buf);
}

std::string CrabUartDisplayService::ListAlarmsJson() {
    std::lock_guard<std::mutex> lock(mutex_);
    time_t epoch_now = 0;
    time(&epoch_now);
    return coord_.alarms().FormatListJson(NowMs64(), static_cast<int64_t>(epoch_now));
}

std::string CrabUartDisplayService::CancelAlarmJson(int id) {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    uint32_t cancelled = coord_.CancelAlarm(id < 0 ? 0u : static_cast<uint32_t>(id), now);
    LogFaceChangeLocked(now);
    ESP_LOGI(TAG, "MCP cancel_alarm id=%d cancelled=%lu", id, static_cast<unsigned long>(cancelled));
    char buf[120];
    std::snprintf(buf, sizeof(buf), "{\"ok\":true,\"cancelled\":%lu,\"active_count\":%lu}",
                  static_cast<unsigned long>(cancelled),
                  static_cast<unsigned long>(coord_.alarms().ActiveCount()));
    return std::string(buf);
}

void CrabUartDisplayService::DismissAlarmRinging() {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    coord_.DismissAlarmRinging(now);
    LogFaceChangeLocked(now);
}

CrabAlarmPollResult CrabUartDisplayService::PollAlarms() {
    std::lock_guard<std::mutex> lock(mutex_);
    time_t epoch_now = 0;
    time(&epoch_now);
    uint64_t now64 = NowMs64();
    auto res = coord_.PollAlarms(now64, static_cast<int64_t>(epoch_now));
    if (res.fired_now) {
        ESP_LOGI(TAG, "ALARM_FIRED id=%lu label=%s", static_cast<unsigned long>(res.fired_id), res.fired_label);
    }
    LogFaceChangeLocked(static_cast<uint32_t>(now64));
    return res;
}

std::string CrabUartDisplayService::GetCompanionStateJson() {
    std::lock_guard<std::mutex> lock(mutex_);
    uint32_t now = NowMs();
    char buf[340];
    std::snprintf(
        buf, sizeof(buf),
        "{\"firmware\":\"A81-CRAB-TOOLS-1\",\"mode\":\"%s\",\"quiet_hours\":%s,"
        "\"backoff_silent\":%s,\"stop_latched\":%s,\"time_synced\":%s,"
        "\"s2_link_ready\":%s,\"target_face_id\":%u,\"active_alarms\":%lu,"
        "\"alarm_ringing\":%s,\"motion_approved\":false}",
        ModeToString(coord_.policy().user_mode()),
        coord_.policy().quiet_hours_active() ? "true" : "false",
        coord_.policy().backoff_silent() ? "true" : "false",
        coord_.policy().stop_latched() ? "true" : "false",
        coord_.policy().time_synced() ? "true" : "false",
        link_.ready ? "true" : "false",
        static_cast<unsigned>(coord_.bridge().ResolveTargetFace(now)),
        static_cast<unsigned long>(coord_.alarms().ActiveCount()),
        coord_.alarms().IsRinging() ? "true" : "false");
    return std::string(buf);
}
