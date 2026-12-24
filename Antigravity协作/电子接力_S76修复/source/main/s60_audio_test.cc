#if CRAB_LOCAL_AUDIO_TEST
#include "audio/audio_service.h"
#include "board.h"
#include "assets.h"
#include "settings.h"
#include "volume_control.h"
#include "model_preflight.h"
#include "voice_commands.h"
#include "voice_matcher.h"
#include <esp_log.h>
#include <esp_heap_caps.h>
#include <esp_mn_models.h>
#include <esp_mn_speech_commands.h>
#include <freertos/queue.h>
#include <fcntl.h>
#include <unistd.h>
#include <atomic>
#include <cstring>
#include <cstdio>
#include <algorithm>

static const char* kTag = "A77";
static const char* kFirmwareId = "A77-LOCAL-MICVOL-2";
static constexpr int kDefaultDetThresholdPercent = 25; // 0.25 (with yi_liang/ying_liang acoustic aliases in FST)

static AudioService audio;
static AudioCodec* codec = nullptr;
static VolumeState volume;
static std::atomic<int> applied_volume{100};
static std::atomic<int> det_threshold_percent{kDefaultDetThresholdPercent};
static std::atomic<bool> det_threshold_dirty{false};
static std::atomic<bool> mn_open_log_requested{false};
static std::atomic<bool> listening{false}, mic_ready{false}, model_failed{false};
static std::atomic<bool> recognition_enabled{false}, model_requested{false}, model_ready{false}, model_loading{false};
static std::atomic<uint32_t> listen_generation{0}, listen_until_ms{0};
static QueueHandle_t recognized;

struct MicCommand {
    int command_id;
    int phrase_id;
    int raw_phrase_id;
    unsigned confidence;
    uint32_t sequence;
    uint32_t generation;
    char mn_string[96];
    char mn_raw[96];
};

static bool init_model(const esp_mn_iface_t*& mn, model_iface_data_t*& data, int& chunk) {
    ESP_LOGI(kTag, "MODEL_INIT_BEGIN free_internal=%u free_psram=%u",
             unsigned(heap_caps_get_free_size(MALLOC_CAP_INTERNAL)),
             unsigned(heap_caps_get_free_size(MALLOC_CAP_SPIRAM)));
    void* packed = nullptr;
    size_t packed_size = 0;
    if (!Assets::GetInstance().GetAssetData("srmodels.bin", packed, packed_size)) {
        ESP_LOGE(kTag, "MIC_MODEL_FAILED asset_missing");
        return false;
    }
    if (const char* error = SrPackCheck(packed, packed_size)) {
        ESP_LOGE(kTag, "MIC_MODEL_FAILED preflight=%s", error);
        return false;
    }
    ESP_LOGI(kTag, "MODEL_PREFLIGHT_OK models=mn6_cn,fst required_files=6");
    auto* models = srmodel_load(packed);
    char* name = models ? esp_srmodel_filter(models, ESP_MN_PREFIX, ESP_MN_CHINESE) : nullptr;
    mn = name ? esp_mn_handle_from_name(name) : nullptr;
    if (!mn) {
        ESP_LOGE(kTag, "MIC_MODEL_FAILED model_handle");
        return false;
    }
    ESP_LOGI(kTag, "MODEL_CREATE_BEGIN model=%s", name);
    data = mn->create(name, 6000);
    if (!data) {
        ESP_LOGE(kTag, "MIC_MODEL_FAILED create_returned_null");
        return false;
    }
    ESP_LOGI(kTag, "MODEL_CREATE_DONE model=%s", name);
    if (mn->get_samp_rate(data) != 16000 || esp_mn_commands_alloc(mn, data) != ESP_OK) {
        ESP_LOGE(kTag, "MIC_MODEL_FAILED initialization");
        return false;
    }
    for (size_t i = 0; i < voice_command_count; ++i) {
        if (esp_mn_commands_add(voice_commands[i].id, voice_commands[i].pinyin) != ESP_OK) {
            ESP_LOGE(kTag, "MIC_MODEL_FAILED command=%u", unsigned(i));
            return false;
        }
    }
    auto* bad = esp_mn_commands_update();
    if (bad && bad->num) {
        ESP_LOGE(kTag, "MIC_MODEL_FAILED vocabulary=%d", bad->num);
        return false;
    }
    float det_thresh = det_threshold_percent.load() / 100.0f;
    mn->set_det_threshold(data, det_thresh);
    det_threshold_dirty = false;
    chunk = mn->get_samp_chunksize(data);
    if (chunk <= 0 || chunk > 4096) {
        ESP_LOGE(kTag, "MIC_MODEL_FAILED chunk");
        return false;
    }
    model_ready = true;
    model_loading = false;
    ESP_LOGI(kTag, "MODEL_READY model=%s sample_rate=16000 channels=1 chunk=%d phrases=%u det_threshold_milli=%u local_only=1",
             name, chunk, unsigned(voice_command_count), unsigned(det_threshold_percent.load() * 10));
    return true;
}

static void mic_worker(void*) {
    const esp_mn_iface_t* mn = nullptr;
    model_iface_data_t* data = nullptr;
    int chunk = 480;
    DcBlocker dc_blocker;
    VoiceIdleResetTracker idle_tracker;
    mic_ready = true;
    ESP_LOGI(kTag, "MIC_INPUT_READY sample_rate=16000 model_deferred=1");

    uint32_t sequence = 0, last_ms = 0, blocked_until = 0;
    int last_id = -1;
    unsigned peak = 0;
    uint32_t samples = 0;
    uint64_t absolute_sum = 0;
    int64_t signed_sum = 0;
    uint32_t mn_calls = 0, mn_timeouts = 0, mn_detected = 0;
    bool was_listening = false;

    while (true) {
        if (model_requested.exchange(false) && !model_ready && !model_failed) {
            model_loading = true;
            bool ok = init_model(mn, data, chunk);
            model_ready = ok;
            model_failed = !ok;
            model_loading = false;
        }
        if (model_ready && det_threshold_dirty.exchange(false)) {
            float t = det_threshold_percent.load() / 100.0f;
            mn->set_det_threshold(data, t);
            ESP_LOGI(kTag, "THRESH_APPLIED det_threshold_milli=%u", unsigned(det_threshold_percent.load() * 10));
        }
        if (model_ready && mn_open_log_requested.exchange(false)) {
            mn->open_log(data);
            ESP_LOGI(kTag, "MN_DEBUG_ENABLED active=1");
        }
        if (!listening) {
            if (was_listening) {
                was_listening = false;
                samples = 0;
                peak = 0;
                absolute_sum = 0;
                signed_sum = 0;
                dc_blocker.Reset();
                idle_tracker.OnModelReset();
            }
            if (model_ready) mn->clean(data);
            vTaskDelay(pdMS_TO_TICKS(30));
            continue;
        }
        if (!was_listening) {
            was_listening = true;
            samples = 0;
            peak = 0;
            absolute_sum = 0;
            signed_sum = 0;
            dc_blocker.Reset();
            idle_tracker.OnModelReset();
            if (model_ready) mn->clean(data);
        }

        uint32_t generation = listen_generation.load();
        uint32_t tick = uint32_t(esp_timer_get_time() / 1000);
        if (int32_t(tick - listen_until_ms.load()) >= 0) {
            listening = false;
            ++listen_generation;
            ESP_LOGI(kTag, "MIC_WINDOW_EXPIRED");
            continue;
        }
        std::vector<int16_t> pcm;
        if (!audio.ReadAudioData(pcm, 16000, recognition_enabled ? chunk : 480)) {
            ESP_LOGE(kTag, "MIC_READ_FAILED");
            listening = false;
            continue;
        }
        std::vector<int16_t> filtered(pcm.size());
        unsigned chunk_peak = 0;
        uint64_t chunk_abs_sum = 0;
        for (size_t i = 0; i < pcm.size(); ++i) {
            int16_t raw_s = pcm[i];
            signed_sum += raw_s;
            int16_t clean_s = dc_blocker.ProcessSample(raw_s);
            filtered[i] = clean_s;
            unsigned a = clean_s < 0 ? unsigned(-int(clean_s)) : unsigned(clean_s);
            peak = std::max(peak, a);
            chunk_peak = std::max(chunk_peak, a);
            absolute_sum += a;
            chunk_abs_sum += a;
        }
        unsigned chunk_mean_abs = pcm.empty() ? 0u : unsigned(chunk_abs_sum / pcm.size());
        samples += pcm.size();
        if (samples >= 16000) {
            int dc_mean = int(signed_sum / int64_t(samples));
            ESP_LOGI(kTag, "MIC_LEVEL samples=%lu peak=%u mean_abs=%u dc_mean=%d input_enabled=%d volume=%d mn_calls=%lu mn_timeouts=%lu mn_detected=%lu speech_active=%d",
                     static_cast<unsigned long>(samples), peak, unsigned(absolute_sum / samples),
                     dc_mean, codec->input_enabled(), applied_volume.load(),
                     static_cast<unsigned long>(mn_calls), static_cast<unsigned long>(mn_timeouts),
                     static_cast<unsigned long>(mn_detected), idle_tracker.speech_active ? 1 : 0);
            samples = 0;
            peak = 0;
            absolute_sum = 0;
            signed_sum = 0;
        }
        if (!recognition_enabled) continue;
        if (!model_ready) {
            ESP_LOGE(kTag, "MIC_MODEL_FAILED recognition_without_model");
            listening = false;
            continue;
        }
        if (!audio.PlaybackIdle()) {
            blocked_until = uint32_t(esp_timer_get_time() / 1000) + 400;
            mn->clean(data);
            idle_tracker.OnModelReset();
            continue;
        }
        if (int32_t(uint32_t(esp_timer_get_time() / 1000) - blocked_until) < 0) {
            mn->clean(data);
            idle_tracker.OnModelReset();
            continue;
        }

        if (idle_tracker.ObserveChunk(chunk_peak, chunk_mean_abs)) {
            mn->clean(data);
        }

        ++mn_calls;
        esp_mn_state_t state = mn->detect(data, filtered.data());
        if (state == ESP_MN_STATE_TIMEOUT) {
            ++mn_timeouts;
            auto* res = mn->get_results(data);
            int top_id = (res && res->num > 0) ? res->command_id[0] : -1;
            unsigned top_prob = (res && res->num > 0) ? unsigned(res->prob[0] * 1000.0f + 0.5f) : 0u;
            char str_tok[64], raw_tok[64];
            VoiceFormatLogToken(res ? res->string : nullptr, str_tok, sizeof(str_tok));
            VoiceFormatLogToken(res ? res->raw_string : nullptr, raw_tok, sizeof(raw_tok));
            ESP_LOGI(kTag, "MN_TIMEOUT calls=%lu timeouts=%lu num=%d top_id=%d top_prob_milli=%u mn_str=%s mn_raw=%s",
                     static_cast<unsigned long>(mn_calls), static_cast<unsigned long>(mn_timeouts),
                     res ? res->num : 0, top_id, top_prob, str_tok, raw_tok);
            mn->clean(data);
            idle_tracker.OnModelReset();
            continue;
        }
        if (state != ESP_MN_STATE_DETECTED) continue;

        ++mn_detected;
        auto* result = mn->get_results(data);
        if (result && result->num > 0) {
            int id = result->command_id[0];
            int raw_phrase = result->phrase_id[0];
            float prob = result->prob[0];
            unsigned min_milli = unsigned(det_threshold_percent.load() * 10);
            int resolved_phrase = ResolveVoicePhraseIndex(voice_commands, voice_command_count, id, raw_phrase, result->string);
            uint32_t now = uint32_t(esp_timer_get_time() / 1000);
            const char* reject_reason = nullptr;
            char str_tok[96], raw_tok[96];
            VoiceFormatLogToken(result->string, str_tok, sizeof(str_tok));
            VoiceFormatLogToken(result->raw_string, raw_tok, sizeof(raw_tok));

            if (VoiceShouldAccept(resolved_phrase, prob, min_milli, id, last_id, now, last_ms, 1200, reject_reason)) {
                MicCommand command{};
                command.command_id = id;
                command.phrase_id = resolved_phrase;
                command.raw_phrase_id = raw_phrase;
                command.confidence = unsigned(prob * 1000.0f + 0.5f);
                command.sequence = ++sequence;
                command.generation = generation;
                std::strncpy(command.mn_string, str_tok, sizeof(command.mn_string) - 1);
                std::strncpy(command.mn_raw, raw_tok, sizeof(command.mn_raw) - 1);
                if (listening && generation == listen_generation.load() && xQueueSend(recognized, &command, 0) == pdTRUE) {
                    last_ms = now;
                    last_id = id;
                } else {
                    ESP_LOGW(kTag, "MIC_QUEUE_FULL id=%d phrase=%d raw_phrase=%d confidence=%u",
                             id, resolved_phrase, raw_phrase, command.confidence);
                }
            } else {
                ESP_LOGW(kTag, "MIC_RESULT_REJECTED reason=%s id=%d phrase=%d raw_phrase=%d confidence=%u min_milli=%u mn_str=%s mn_raw=%s",
                         reject_reason ? reject_reason : "unknown", id, resolved_phrase, raw_phrase,
                         unsigned(prob * 1000.0f + 0.5f), unsigned(det_threshold_percent.load() * 10),
                         str_tok, raw_tok);
            }
        } else {
            ESP_LOGW(kTag, "MIC_RESULT_EMPTY num=%d", result ? result->num : -1);
        }
        mn->clean(data);
        idle_tracker.OnModelReset();
    }
}

static bool apply_volume(VolumeKind kind, int value, const char* source, uint32_t sequence) {
    VolumeState next = volume;
    if (!VolumeApply(next, kind, value)) {
        ESP_LOGW(kTag, "VOLUME_REJECTED source=%s", source);
        return false;
    }
    if (next.value != volume.value) codec->SetOutputVolume(next.value);
    if (codec->output_volume() != next.value) {
        ESP_LOGE(kTag, "VOLUME_APPLY_FAILED");
        return false;
    }
    volume = next;
    applied_volume = volume.value;
    ESP_LOGI(kTag, "VOLUME_APPLIED value=%d source=%s sequence=%lu mic_enabled=%d",
             volume.value, source, static_cast<unsigned long>(sequence), codec->input_enabled());
    return true;
}

extern "C" void app_main() {
    ESP_ERROR_CHECK(nvs_flash_init());
    codec = Board::GetInstance().GetAudioCodec();
    audio.Initialize(codec);
    audio.Start();
    Settings saved("audio", false);
    int initial = saved.GetInt("output_volume", 100);
    if (initial < 0 || initial > 100) initial = 100;
    volume.value = initial;
    volume.last_audible = initial > 0 ? initial : 100;
    codec->SetOutputVolume(initial);
    applied_volume = initial;
    recognized = xQueueCreate(8, sizeof(MicCommand));
    ESP_ERROR_CHECK(recognized ? ESP_OK : ESP_ERR_NO_MEM);
    if (xTaskCreate(mic_worker, "a77_mic", 12288, nullptr, 4, nullptr) != pdPASS) {
        ESP_ERROR_CHECK(ESP_ERR_NO_MEM);
    }
    fcntl(STDIN_FILENO, F_SETFL, O_NONBLOCK);
    ESP_LOGI(kTag, "%s no_network=1 volume=%d det_threshold_milli=%u saved_policy=retain_valid_0_100 fallback=100 mic_requires_explicit_start=1 model_requires_explicit_init=1",
             kFirmwareId, volume.value, unsigned(det_threshold_percent.load() * 10));

    char line[48];
    unsigned length = 0;
    bool overflow = false;
    while (true) {
        int ch = getchar();
        if (ch != EOF) {
            if (ch == '\n' || ch == '\r') {
                if (length || overflow) {
                    line[length] = 0;
                    if (overflow) {
                        ESP_LOGW(kTag, "COMMAND_REJECTED too_long");
                    } else if (!strcmp(line, "STATUS")) {
                        ESP_LOGI(kTag, "%s volume=%d mic_ready=%d model_ready=%d model_loading=%d listening=%d model_failed=%d idle=%d det_threshold_milli=%u",
                                 kFirmwareId, volume.value, mic_ready.load(), model_ready.load(),
                                 model_loading.load(), listening.load(), model_failed.load(),
                                 audio.PlaybackIdle(), unsigned(det_threshold_percent.load() * 10));
                    } else if (!strcmp(line, "MODEL_INIT")) {
                        if (!listening && !model_loading && !model_ready && !model_failed) {
                            model_requested = true;
                            ESP_LOGI(kTag, "MODEL_INIT_REQUESTED");
                        } else {
                            ESP_LOGW(kTag, "MODEL_INIT_REJECTED busy_or_already_attempted");
                        }
                    } else if (!strcmp(line, "MIC_START") || !strcmp(line, "MIC_LEVEL_START")) {
                        bool wants_recognition = !strcmp(line, "MIC_START");
                        if (mic_ready && !model_loading && (!wants_recognition || model_ready)) {
                            ++listen_generation;
                            recognition_enabled = wants_recognition;
                            listen_until_ms = uint32_t(esp_timer_get_time() / 1000) + 180000;
                            listening = true;
                            ESP_LOGI(kTag, "MIC_LISTENING active=1 max_seconds=180 recognition=%d det_threshold_milli=%u",
                                     wants_recognition, unsigned(det_threshold_percent.load() * 10));
                        } else {
                            ESP_LOGW(kTag, "MIC_NOT_READY");
                        }
                    } else if (!strcmp(line, "MIC_STOP")) {
                        listening = false;
                        ++listen_generation;
                        ESP_LOGI(kTag, "MIC_LISTENING active=0");
                    } else if (!strncmp(line, "THRESH ", 7)) {
                        int pct = 0;
                        if (VoiceParseThresholdPercent(line + 7, pct)) {
                            det_threshold_percent = pct;
                            if (model_ready) det_threshold_dirty = true;
                            ESP_LOGI(kTag, "THRESH_SET det_threshold_milli=%u", unsigned(pct * 10));
                        } else {
                            ESP_LOGW(kTag, "THRESH_REJECTED range_10_95");
                        }
                    } else if (!strcmp(line, "MN_DEBUG")) {
                        if (model_ready) {
                            mn_open_log_requested = true;
                            ESP_LOGI(kTag, "MN_DEBUG_REQUESTED");
                        } else {
                            ESP_LOGW(kTag, "MN_DEBUG_REJECTED model_not_ready");
                        }
                    } else if (!strncmp(line, "VOLUME ", 7)) {
                        int requested = -1;
                        if (VolumeParseInteger(line + 7, requested) && audio.PlaybackIdle()) {
                            apply_volume(VolumeKind::Set, requested, "serial", 0);
                        } else {
                            ESP_LOGW(kTag, "VOLUME_REJECTED source=serial invalid_or_busy");
                        }
                    } else if (!strcmp(line, "TONE")) {
                        if (audio.PlaybackIdle()) {
                            audio.PlayEffect(SFX_PARTY, uint32_t(esp_timer_get_time() / 1000) | 1, audio.AudioEpoch());
                        }
                    } else if (!strcmp(line, "STOP")) {
                        audio.ResetDecoder("STOP");
                    } else {
                        ESP_LOGW(kTag, "COMMAND_REJECTED unknown");
                    }
                }
                length = 0;
                overflow = false;
            } else if (length < sizeof(line) - 1) {
                line[length++] = char(ch);
            } else {
                overflow = true;
            }
        } else {
            clearerr(stdin);
        }

        if (audio.PlaybackIdle()) {
            MicCommand command;
            if (xQueueReceive(recognized, &command, 0) == pdTRUE) {
                if (!listening || command.generation != listen_generation.load()) {
                    ESP_LOGW(kTag, "MIC_OLD_COMMAND_DROPPED");
                    continue;
                }
                const auto& phrase = voice_commands[command.phrase_id];
                ESP_LOGI(kTag, "VOICE_RECOGNIZED source=multinet model=mn6_cn sequence=%lu command_id=%d phrase_id=%d raw_phrase_id=%d confidence_milli=%u mn_str=%s mn_raw=%s phrase_cn=%s recognized_pinyin=%s",
                         static_cast<unsigned long>(command.sequence), command.command_id, command.phrase_id,
                         command.raw_phrase_id, command.confidence, command.mn_string, command.mn_raw,
                         phrase.chinese, phrase.pinyin);
                if (command.command_id >= 1 && command.command_id <= 101) {
                    apply_volume(VolumeKind::Set, command.command_id - 1, "microphone", command.sequence);
                } else if (command.command_id == 102) {
                    apply_volume(VolumeKind::Relative, 10, "microphone", command.sequence);
                } else if (command.command_id == 103) {
                    apply_volume(VolumeKind::Relative, -10, "microphone", command.sequence);
                } else if (command.command_id == 104) {
                    apply_volume(VolumeKind::Set, 0, "microphone", command.sequence);
                } else if (command.command_id == 105) {
                    apply_volume(VolumeKind::Restore, 0, "microphone", command.sequence);
                }
            }
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}
#endif
