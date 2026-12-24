#include "crab_link.h"
#include "crab_faces.h"
#include "crab_face_bridge.h"

#include "driver/gpio.h"
#include "driver/uart.h"
#include "esp_log.h"
#include "esp_random.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"
#include "sdkconfig.h"

#include <cstdio>
#include <cstring>

static const char* TAG = "crab_a78";

static inline uint32_t now_ms() {
    return static_cast<uint32_t>(esp_timer_get_time() / 1000ULL);
}

static void uart1_tx(void* user, const uint8_t* p, size_t n) {
    (void)user;
    int written = uart_write_bytes(UART_NUM_1, p, n);
    if (written != static_cast<int>(n)) {
        ESP_LOGE(TAG, "UART1 write failure (%d/%u)", written, static_cast<unsigned>(n));
    }
}

static void init_uart1(int tx_pin, int rx_pin) {
    uart_config_t config = {};
    config.baud_rate = 115200;
    config.data_bits = UART_DATA_8_BITS;
    config.parity = UART_PARITY_DISABLE;
    config.stop_bits = UART_STOP_BITS_1;
    config.flow_ctrl = UART_HW_FLOWCTRL_DISABLE;
    config.source_clk = UART_SCLK_DEFAULT;
    ESP_ERROR_CHECK(uart_param_config(UART_NUM_1, &config));
    ESP_ERROR_CHECK(uart_set_pin(UART_NUM_1, tx_pin, rx_pin, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE));
    ESP_ERROR_CHECK(uart_driver_install(UART_NUM_1, 1024, 512, 0, nullptr, 0));
}

#if CONFIG_IDF_TARGET_ESP32S2

// ============================================================================
// ESP32-S2: UART1 Server (TX=17, RX=16) + Hardware-Verified V31 SSD1309 OLED
// (Waveshare 17009 128x32 7-wire SPI: CLK=6, DIN=10, CS=13, DC=4, RST=2)
// ============================================================================

static_assert(!CRAB_DEBUG_BORDER, "V31 production faces must be borderless");
static_assert(FACE_COUNT == 30, "Expected 30 CrabFaceId entries");
static_assert(CRAB_EYE_W == 16 && CRAB_EYE_H == 22 && CRAB_EYE_GAP == 62, "V31 geometry mismatch");
static_assert(sizeof(CrabFaceEngine::fb) == 512, "SSD1309 128x32 framebuffer must be 512 bytes");

namespace {

constexpr gpio_num_t kPinOledClk = GPIO_NUM_6;
constexpr gpio_num_t kPinOledDin = GPIO_NUM_10;
constexpr gpio_num_t kPinOledCs  = GPIO_NUM_13;
constexpr gpio_num_t kPinOledDc  = GPIO_NUM_4;
constexpr gpio_num_t kPinOledRst = GPIO_NUM_2;

constexpr uint8_t kSsd1309InitSeq[24] = {
    0xAE, 0x00, 0x10, 0x40, 0x81, 0x80, 0xA1, 0xA6,
    0xA8, 0x1F, 0xC8, 0xD3, 0x00, 0xD5, 0xF0, 0xD8,
    0x05, 0xD9, 0xC2, 0xDA, 0x12, 0xDB, 0x08, 0xAF
};

void oled_tx_byte(uint8_t value, bool is_data) {
    gpio_set_level(kPinOledClk, 0);
    gpio_set_level(kPinOledDc, is_data ? 1 : 0);
    gpio_set_level(kPinOledCs, 0);
    esp_rom_delay_us(2);
    for (int bit = 7; bit >= 0; --bit) {
        gpio_set_level(kPinOledClk, 0);
        gpio_set_level(kPinOledDin, (value >> bit) & 0x01);
        esp_rom_delay_us(2);
        gpio_set_level(kPinOledClk, 1);
        esp_rom_delay_us(2);
    }
    gpio_set_level(kPinOledClk, 0);
    esp_rom_delay_us(2);
    gpio_set_level(kPinOledCs, 1);
}

void oled_cmd(uint8_t c) {
    oled_tx_byte(c, false);
}

void oled_flush_page(uint8_t page, const uint8_t* fb) {
    oled_cmd(static_cast<uint8_t>(0xB0 + (page & 0x03)));
    oled_cmd(0x00);
    oled_cmd(0x10);
    const uint8_t* row = fb + static_cast<size_t>(page & 0x03) * 128;
    for (int x = 0; x < 128; ++x) {
        oled_tx_byte(row[x], true);
    }
}

void oled_init_v31() {
    gpio_config_t io = {};
    io.mode = GPIO_MODE_OUTPUT;
    io.pin_bit_mask = (1ULL << kPinOledClk) |
                      (1ULL << kPinOledDin) |
                      (1ULL << kPinOledCs)  |
                      (1ULL << kPinOledDc)  |
                      (1ULL << kPinOledRst);
    io.pull_down_en = GPIO_PULLDOWN_DISABLE;
    io.pull_up_en = GPIO_PULLUP_DISABLE;
    io.intr_type = GPIO_INTR_DISABLE;
    ESP_ERROR_CHECK(gpio_config(&io));

    gpio_set_level(kPinOledCs, 1);
    gpio_set_level(kPinOledClk, 0);
    gpio_set_level(kPinOledDin, 0);
    gpio_set_level(kPinOledDc, 0);

    gpio_set_level(kPinOledRst, 1);
    vTaskDelay(pdMS_TO_TICKS(100));
    gpio_set_level(kPinOledRst, 0);
    vTaskDelay(pdMS_TO_TICKS(100));
    gpio_set_level(kPinOledRst, 1);
    vTaskDelay(pdMS_TO_TICKS(100));

    for (uint8_t c : kSsd1309InitSeq) {
        oled_cmd(c);
    }
}

struct S2AppCtx {
    CrabFaceEngine engine;
    bool face_dirty = true;
    uint8_t next_page = 0;
};

S2AppCtx s2_ctx;
cl_link s2_link;

void s2_on_event(void* user, int ev, uint16_t seq, uint8_t val) {
    auto* ctx = static_cast<S2AppCtx*>(user);
    if (ev == CL_EV_FACE) {
        CrabFaceId id = (val < FACE_COUNT) ? static_cast<CrabFaceId>(val) : FACE_IDLE;
        ctx->engine.setFace(id, now_ms());
        ctx->face_dirty = true;
        ctx->next_page = 0;
        ESP_LOGI(TAG, "A78-S2 FACE_APPLIED seq=%u face=%u", seq, static_cast<unsigned>(id));
    } else if (ev == CL_EV_READY) {
        ESP_LOGI(TAG, "A78-S2 LINK_READY peer=%lu", static_cast<unsigned long>(s2_link.peer));
    } else if (ev == CL_EV_SAFE) {
        ESP_LOGW(TAG, "A78-S2 SAFE reason=%u face=%u", val, static_cast<unsigned>(ctx->engine.currentFace()));
    }
}

}  // namespace

extern "C" void app_main(void) {
    init_uart1(17, 16);
    oled_init_v31();

    uint32_t t0 = now_ms();
    s2_ctx.engine.begin(t0);
    s2_ctx.engine.setFace(FACE_IDLE, t0);
    s2_ctx.engine.render(t0);
    for (uint8_t page = 0; page < 4; ++page) {
        oled_flush_page(page, s2_ctx.engine.fb);
    }
    s2_ctx.face_dirty = false;
    s2_ctx.next_page = 0;

    cl_init(&s2_link, false, 1, uart1_tx, s2_on_event, &s2_ctx);
    ESP_LOGI(TAG, "A78-S2-FACE-LINK-1 uart1_tx=17 uart1_rx=16 oled=CLK6/DIN10/CS13/DC4/RST2 faces=30 test_wait=0");

    uint8_t rx_buf[128];
    while (true) {
        uint32_t now = now_ms();
        int n = uart_read_bytes(UART_NUM_1, rx_buf, sizeof(rx_buf), 0);
        if (n > 0) {
            cl_feed(&s2_link, rx_buf, static_cast<size_t>(n), now);
        }
        cl_tick(&s2_link, now);

        // Render full 512-byte framebuffer on page 0 (or immediately after face switch),
        // then flush 1 OLED page (~4.2ms) per 10ms tick (~25 FPS) without starving UART1.
        if (s2_ctx.face_dirty || s2_ctx.next_page == 0) {
            s2_ctx.engine.render(now);
            s2_ctx.face_dirty = false;
            s2_ctx.next_page = 0;
        }
        oled_flush_page(s2_ctx.next_page, s2_ctx.engine.fb);
        s2_ctx.next_page = static_cast<uint8_t>((s2_ctx.next_page + 1) & 0x03);

        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

#elif CONFIG_IDF_TARGET_ESP32S3

// ============================================================================
// ESP32-S3: UART1 Client (TX=9, RX=10) + CrabFaceBridge Emotion & State Bench
// ============================================================================

namespace {

struct ConsoleLine {
    char text[64];
};

QueueHandle_t s3_cmd_queue = nullptr;
cl_link s3_link;
CrabFaceBridge s3_bridge;

void s3_on_event(void* user, int ev, uint16_t seq, uint8_t val) {
    (void)user;
    if (ev == CL_EV_READY) {
        s3_bridge.ResetLinkSync();
        ESP_LOGI(TAG, "A78-S3 LINK_READY session=%lu", static_cast<unsigned long>(s3_link.session));
    } else if (ev == CL_EV_DONE) {
        ESP_LOGI(TAG, "A78-S3 DONE seq=%u result=%u", seq, val);
    } else if (ev == CL_EV_ERROR) {
        ESP_LOGW(TAG, "A78-S3 ERR seq=%u code=%u", seq, val);
    } else if (ev == CL_EV_SAFE) {
        s3_bridge.ResetLinkSync();
        ESP_LOGW(TAG, "A78-S3 SAFE reason=%u", val);
    }
}

void s3_console_task(void* arg) {
    (void)arg;
    ConsoleLine line = {};
    while (true) {
        if (std::fgets(line.text, sizeof(line.text), stdin) != nullptr) {
            size_t len = std::strlen(line.text);
            while (len > 0 && (line.text[len - 1] == '\r' || line.text[len - 1] == '\n')) {
                line.text[--len] = '\0';
            }
            if (len > 0 && s3_cmd_queue != nullptr) {
                xQueueSend(s3_cmd_queue, &line, 0);
            }
        } else {
            vTaskDelay(pdMS_TO_TICKS(50));
        }
    }
}

void handle_console_command(const char* raw, uint32_t now) {
    char cmd[24] = {};
    char arg[32] = {};
    int parsed = std::sscanf(raw, "%23s %31s", cmd, arg);
    if (parsed <= 0) return;

    if (CrabStrEqIgnoreCase(cmd, "EMOTION") && parsed >= 2) {
        s3_bridge.OnCloudEmotion(arg, now);
        ESP_LOGI(TAG, "CMD EMOTION=%s -> target_face=%u", arg, static_cast<unsigned>(s3_bridge.ResolveTargetFace(now)));
    } else if (CrabStrEqIgnoreCase(cmd, "STATE") && parsed >= 2) {
        if (CrabStrEqIgnoreCase(arg, "idle"))        s3_bridge.OnDeviceState(CrabDeviceState::Idle, now);
        else if (CrabStrEqIgnoreCase(arg, "wake"))   s3_bridge.OnDeviceState(CrabDeviceState::Wake, now);
        else if (CrabStrEqIgnoreCase(arg, "listen")) s3_bridge.OnDeviceState(CrabDeviceState::Listen, now);
        else if (CrabStrEqIgnoreCase(arg, "think"))  s3_bridge.OnDeviceState(CrabDeviceState::Think, now);
        else if (CrabStrEqIgnoreCase(arg, "talk"))   s3_bridge.OnDeviceState(CrabDeviceState::Talk, now);
        else if (CrabStrEqIgnoreCase(arg, "error"))  s3_bridge.OnDeviceState(CrabDeviceState::Error, now);
        else {
            ESP_LOGW(TAG, "Unknown STATE=%s", arg);
            return;
        }
        ESP_LOGI(TAG, "CMD STATE=%s -> target_face=%u", arg, static_cast<unsigned>(s3_bridge.ResolveTargetFace(now)));
    } else if (CrabStrEqIgnoreCase(cmd, "MODE") && parsed >= 2) {
        if (CrabStrEqIgnoreCase(arg, "companion"))      s3_bridge.SetMode(CrabUserMode::Companion);
        else if (CrabStrEqIgnoreCase(arg, "focus_dnd")) s3_bridge.SetMode(CrabUserMode::FocusDnd);
        else if (CrabStrEqIgnoreCase(arg, "care_chat")) s3_bridge.SetMode(CrabUserMode::CareChat);
        else {
            ESP_LOGW(TAG, "Unknown MODE=%s", arg);
            return;
        }
        ESP_LOGI(TAG, "CMD MODE=%s -> target_face=%u", arg, static_cast<unsigned>(s3_bridge.ResolveTargetFace(now)));
    } else if (CrabStrEqIgnoreCase(cmd, "QUIET") && parsed >= 2) {
        s3_bridge.SetQuietNight(arg[0] == '1');
        ESP_LOGI(TAG, "CMD QUIET=%d -> target_face=%u", arg[0] == '1' ? 1 : 0, static_cast<unsigned>(s3_bridge.ResolveTargetFace(now)));
    } else if (CrabStrEqIgnoreCase(cmd, "STOP")) {
        s3_bridge.TriggerStop(now);
        ESP_LOGI(TAG, "CMD STOP -> CL_STOP (FACE_CALM=12)");
    } else if (CrabStrEqIgnoreCase(cmd, "STATUS")) {
        ESP_LOGI(TAG, "STATUS ready=%d session=%lu target_face=%u last_sent=%u stop_latched=%d",
                 s3_link.ready ? 1 : 0,
                 static_cast<unsigned long>(s3_link.session),
                 static_cast<unsigned>(s3_bridge.ResolveTargetFace(now)),
                 static_cast<unsigned>(s3_bridge.last_sent_face),
                 s3_bridge.stop_latched ? 1 : 0);
    } else {
        ESP_LOGW(TAG, "Commands: EMOTION <tag> | STATE idle|wake|listen|think|talk|error | MODE companion|focus_dnd|care_chat | QUIET 0|1 | STOP | STATUS");
    }
}

}  // namespace

extern "C" void app_main(void) {
    init_uart1(9, 10);
    cl_init(&s3_link, true, esp_random(), uart1_tx, s3_on_event, nullptr);

    s3_cmd_queue = xQueueCreate(8, sizeof(ConsoleLine));
    xTaskCreate(s3_console_task, "a78_console", 3072, nullptr, 2, nullptr);

    ESP_LOGI(TAG, "A78-S3-FACE-BRIDGE-1 uart1_tx=9 uart1_rx=10 modes=3 emotions=21+");

    uint8_t rx_buf[128];
    ConsoleLine line = {};
    while (true) {
        uint32_t now = now_ms();
        int n = uart_read_bytes(UART_NUM_1, rx_buf, sizeof(rx_buf), 0);
        if (n > 0) {
            cl_feed(&s3_link, rx_buf, static_cast<size_t>(n), now);
        }
        while (s3_cmd_queue != nullptr && xQueueReceive(s3_cmd_queue, &line, 0) == pdTRUE) {
            handle_console_command(line.text, now);
        }
        cl_tick(&s3_link, now);
        s3_bridge.SyncToLink(&s3_link, now);
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

#else
#error "A78 dual-board expression link supports only esp32s2 and esp32s3"
#endif
