#include "wifi_board.h"
#include "codecs/es8311_audio_codec.h"
#include "display/display.h"
#include "application.h"
#include "button.h"
#include "config.h"
#include "led/circular_strip.h"
#include "assets/lang_config.h"
#include "mcp_server.h"
#include "crab/crab_uart_display_service.h"

#include <esp_log.h>
#include <driver/i2c_master.h>

#define TAG "EspBoxBoardLite"

class EspBoxBoardLite : public WifiBoard {
private:
    i2c_master_bus_handle_t i2c_bus_;
    Button boot_button_;

    void InitializeI2c() {
        i2c_master_bus_config_t i2c_bus_cfg = {
            .i2c_port = (i2c_port_t)1,
            .sda_io_num = AUDIO_CODEC_I2C_SDA_PIN,
            .scl_io_num = AUDIO_CODEC_I2C_SCL_PIN,
            .clk_source = I2C_CLK_SRC_DEFAULT,
            .glitch_ignore_cnt = 7,
            .intr_priority = 0,
            .trans_queue_depth = 0,
            .flags = {
                .enable_internal_pullup = 1,
            },
        };
        ESP_ERROR_CHECK(i2c_new_master_bus(&i2c_bus_cfg, &i2c_bus_));
    }

    void InitializeButtons() {
        boot_button_.OnClick([this]() {
            auto& app = Application::GetInstance();
            if (app.GetDeviceState() == kDeviceStateStarting) {
                EnterWifiConfigMode();
                return;
            }
            app.ToggleChatState();
        });
    }

    void InitializeCrabTools() {
        auto& mcp = McpServer::GetInstance();
        mcp.AddTool("self.crab.set_mode",
            "Switch Qianqian companion mode: companion, focus_dnd, or care_chat.",
            PropertyList({
                Property("mode", kPropertyTypeString)
            }),
            [](const PropertyList& properties) -> ReturnValue {
                auto mode_str = properties["mode"].value<std::string>();
                CrabUserMode mode = CrabUserMode::Companion;
                if (mode_str == "focus_dnd") {
                    mode = CrabUserMode::FocusDnd;
                } else if (mode_str == "care_chat") {
                    mode = CrabUserMode::CareChat;
                } else if (mode_str != "companion") {
                    return false;
                }
                auto& crab = CrabUartDisplayService::GetInstance();
                crab.SetUserMode(mode);
                if (mode == CrabUserMode::FocusDnd) {
                    // Stop speaking cleanly FIRST, then settle S2 OLED onto FACE_FOCUS(13) / FACE_SLEEP(22)
                    // instead of leaving it stuck on FACE_CALM(12).
                    Application::GetInstance().Schedule([]() {
                        Application::GetInstance().AbortSpeaking(kAbortReasonNone);
                        CrabUartDisplayService::GetInstance().SettleFocusDndQuietFace();
                    });
                }
                return crab.GetCompanionStateJson();
            });

        mcp.AddTool("self.crab.get_companion_state",
            "Return real-time Qianqian mode, Shanghai quiet hours gate, backoff state, and S2 UART link status.",
            PropertyList(),
            [](const PropertyList&) -> ReturnValue {
                return CrabUartDisplayService::GetInstance().GetCompanionStateJson();
            });

        mcp.AddTool("self.crab.request_motion_intent",
            "Check semantic motion intent against trusted mechanical approval gate (returns honest ACT_NONE while disabled).",
            PropertyList({
                Property("intent", kPropertyTypeString)
            }),
            [](const PropertyList& properties) -> ReturnValue {
                auto req = properties["intent"].value<std::string>();
                auto res = CrabEvaluateMotionIntent(req.c_str());
                char buf[220];
                std::snprintf(
                    buf, sizeof(buf),
                    "{\"requested\":\"%s\",\"approved\":%s,\"executed\":%s,\"degraded_to\":\"%s\",\"reason\":\"%s\"}",
                    req.c_str(),
                    res.approved ? "true" : "false",
                    res.executed ? "true" : "false",
                    res.degraded_to,
                    res.reason);
                return std::string(buf);
            });

        mcp.AddTool("self.crab.stop_now",
            "P0 silent stop: immediately abort speaking, dismiss ringing alarm, and switch S2 OLED to FACE_CALM(12) without extra speech.",
            PropertyList(),
            [](const PropertyList&) -> ReturnValue {
                auto& app = Application::GetInstance();
                app.Schedule([&app]() {
                    CrabUartDisplayService::GetInstance().DismissAlarmRinging();
                    app.AbortSpeaking(kAbortReasonNone);
                });
                return true;
            });

        mcp.AddTool("self.crab.set_timer",
            "Set a local countdown timer/reminder on Qianqian (5 to 86400 seconds, e.g. 60 for 1 min, 600 for 10 min). Rings audibly on the robot and shows reminder face even when idle.",
            PropertyList({
                Property("seconds", kPropertyTypeInteger, 5, 86400),
                Property("label", kPropertyTypeString, std::string("reminder"))
            }),
            [](const PropertyList& properties) -> ReturnValue {
                int seconds = properties["seconds"].value<int>();
                auto label = properties["label"].value<std::string>();
                return CrabUartDisplayService::GetInstance().ScheduleTimerJson(seconds, label);
            });

        mcp.AddTool("self.crab.set_alarm",
            "Set a local wall-clock alarm in Asia/Shanghai 24-hour time (hour 0-23, minute 0-59). Rings audibly on the robot when time arrives.",
            PropertyList({
                Property("hour", kPropertyTypeInteger, 0, 23),
                Property("minute", kPropertyTypeInteger, 0, 59),
                Property("label", kPropertyTypeString, std::string("alarm"))
            }),
            [](const PropertyList& properties) -> ReturnValue {
                int hour = properties["hour"].value<int>();
                int minute = properties["minute"].value<int>();
                auto label = properties["label"].value<std::string>();
                return CrabUartDisplayService::GetInstance().ScheduleAlarmJson(hour, minute, label);
            });

        mcp.AddTool("self.crab.list_alarms",
            "List all active local timers and wall-clock alarms with remaining seconds and labels.",
            PropertyList(),
            [](const PropertyList&) -> ReturnValue {
                return CrabUartDisplayService::GetInstance().ListAlarmsJson();
            });

        mcp.AddTool("self.crab.cancel_alarm",
            "Cancel a local timer/alarm by id, or pass id=0 to cancel all active timers/alarms and stop ringing.",
            PropertyList({
                Property("id", kPropertyTypeInteger, 0, 0, 9999)
            }),
            [](const PropertyList& properties) -> ReturnValue {
                int id = properties["id"].value<int>();
                return CrabUartDisplayService::GetInstance().CancelAlarmJson(id);
            });

        mcp.AddTool("self.crab.set_expression",
            "Show a specific Qianqian OLED expression (24 faces: happy, wink, laugh, love, starry, playful, calm, focus, sure, serious, curious, checkin, surprise, shy, angry, comfort, sleep, party, teary, cry, sweat, dizzy, coding, coffee; also accepts Chinese names). Use whenever the user asks for an expression or to match vivid emotion.",
            PropertyList({
                Property("expression", kPropertyTypeString),
                Property("hold_seconds", kPropertyTypeInteger, 6, 2, 15)
            }),
            [](const PropertyList& properties) -> ReturnValue {
                auto expr = properties["expression"].value<std::string>();
                int hold = properties["hold_seconds"].value<int>();
                return CrabUartDisplayService::GetInstance().SetExplicitExpressionJson(expr, hold);
            });
    }

public:
    EspBoxBoardLite() : boot_button_(BOOT_BUTTON_GPIO) {
        InitializeI2c();
#if !CRAB_LOCAL_AUDIO_TEST
        InitializeButtons();
        InitializeCrabTools();
#endif
    }

#if !CRAB_LOCAL_AUDIO_TEST
    virtual Display* GetDisplay() override {
        return &CrabUartDisplayService::GetInstance();
    }
#endif

    virtual Led* GetLed() override {
        static CircularStrip led(BUILTIN_LED_GPIO, 1);
        return &led;
    }

    virtual AudioCodec* GetAudioCodec() override {
        static Es8311AudioCodec audio_codec(
            i2c_bus_, I2C_NUM_1,
            AUDIO_INPUT_SAMPLE_RATE,
            AUDIO_OUTPUT_SAMPLE_RATE,
            AUDIO_I2S_GPIO_MCLK,
            AUDIO_I2S_GPIO_BCLK,
            AUDIO_I2S_GPIO_WS,
            AUDIO_I2S_GPIO_DOUT,
            AUDIO_I2S_GPIO_DIN,
            AUDIO_CODEC_PA_PIN,
            AUDIO_CODEC_ES8311_ADDR);
        return &audio_codec;
    }


};

DECLARE_BOARD(EspBoxBoardLite);
