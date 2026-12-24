#pragma once
#include <stddef.h>
#include <stdint.h>
#include <cstring>
#include <cmath>
#include <algorithm>
#include "voice_commands.h"

// 1-pole DC blocker (fc ~= 13 Hz @ 16 kHz): y[n] = x[n] - x[n-1] + R * y[n-1]
struct DcBlocker {
    float prev_x = 0.0f;
    float prev_y = 0.0f;
    static constexpr float kPole = 0.995f;

    void Reset() {
        prev_x = 0.0f;
        prev_y = 0.0f;
    }

    int16_t ProcessSample(int16_t sample) {
        float x = static_cast<float>(sample);
        float y = x - prev_x + kPole * prev_y;
        prev_x = x;
        prev_y = y;
        if (y > 32767.0f) return 32767;
        if (y < -32768.0f) return -32768;
        return static_cast<int16_t>(y >= 0.0f ? (y + 0.5f) : (y - 0.5f));
    }

    void ProcessBlock(const int16_t* input, int16_t* output, size_t count) {
        for (size_t i = 0; i < count; ++i) {
            output[i] = ProcessSample(input[i]);
        }
    }
};

// Compare normalized pinyin strings (ignoring leading/trailing spaces and collapsing multi-spaces).
inline bool VoicePinyinEquals(const char* a, const char* b) {
    if (!a || !b) return false;
    while (*a == ' ' || *a == '\t') ++a;
    while (*b == ' ' || *b == '\t') ++b;
    while (*a && *b) {
        if (*a == ' ' || *a == '\t') {
            if (*b != ' ' && *b != '\t') return false;
            while (*a == ' ' || *a == '\t') ++a;
            while (*b == ' ' || *b == '\t') ++b;
            if (!*a || !*b) break;
            continue;
        }
        if (*a != *b) return false;
        ++a;
        ++b;
    }
    while (*a == ' ' || *a == '\t') ++a;
    while (*b == ' ' || *b == '\t') ++b;
    return *a == '\0' && *b == '\0';
}

// Resolve a MultiNet6 detection result to a valid voice_commands[] index.
// In MN6 FST mode (search method 2), result->phrase_id[0] may be 0 or -1 instead
// of the linked-list index; matching (command_id, mn_string) avoids falsely
// rejecting valid recognitions.
inline int ResolveVoicePhraseIndex(const VoiceCommand* table, size_t count,
                                   int command_id, int raw_phrase_id,
                                   const char* mn_string) {
    if (!table || count == 0 || command_id <= 0) return -1;
    bool has_str = (mn_string != nullptr && mn_string[0] != '\0');

    // 1. Exact hit on raw_phrase_id if in-bounds, id matches, and (when string present) pinyin matches.
    if (raw_phrase_id >= 0 && static_cast<size_t>(raw_phrase_id) < count &&
        table[raw_phrase_id].id == command_id) {
        if (!has_str || VoicePinyinEquals(table[raw_phrase_id].pinyin, mn_string)) {
            return raw_phrase_id;
        }
    }

    // 2. Match both command_id and recognized pinyin string (handles duplicate command_id variants).
    if (has_str) {
        for (size_t i = 0; i < count; ++i) {
            if (table[i].id == command_id && VoicePinyinEquals(table[i].pinyin, mn_string)) {
                return static_cast<int>(i);
            }
        }
    }

    // 3. Fallback: first entry with matching command_id (safe when MN6 leaves phrase_id=0 and string empty/normalized).
    for (size_t i = 0; i < count; ++i) {
        if (table[i].id == command_id) {
            return static_cast<int>(i);
        }
    }
    return -1;
}

// Evaluate whether a MultiNet6 detection should be accepted or rejected with an explicit reason.
inline bool VoiceShouldAccept(int resolved_phrase, float prob, unsigned min_milli,
                              int command_id, int last_id,
                              uint32_t now_ms, uint32_t last_ms,
                              uint32_t debounce_ms, const char*& reject_reason) {
    if (resolved_phrase < 0) {
        reject_reason = "unknown_id";
        return false;
    }
    if (!(prob >= 0.0f) || static_cast<unsigned>(prob * 1000.0f + 0.5f) < min_milli) {
        reject_reason = "low_prob";
        return false;
    }
    if (command_id == last_id && static_cast<uint32_t>(now_ms - last_ms) < debounce_ms) {
        reject_reason = "debounce";
        return false;
    }
    reject_reason = nullptr;
    return true;
}

// Tracks idle silence before speech onset so MN6's 6000ms timer is periodically reset
// during pure silence and never expires mid-sentence when the user begins speaking.
// Once speech onset is detected, speech_active stays true until MN6 finishes
// (DETECTED or TIMEOUT) and OnModelReset() is called.
struct VoiceIdleResetTracker {
    bool speech_active = false;
    uint32_t idle_chunks = 0;
    static constexpr unsigned kSpeechPeakThreshold = 650;
    static constexpr unsigned kSpeechMeanAbsThreshold = 120;
    static constexpr uint32_t kIdleCleanChunks = 40; // ~1.28s at 512 samples / 16 kHz

    void OnModelReset() {
        speech_active = false;
        idle_chunks = 0;
    }

    // Returns true if caller should call mn->clean(data) BEFORE feeding more audio
    // (only happens while speech_active == false and enough pure silence elapsed).
    bool ObserveChunk(unsigned chunk_peak, unsigned chunk_mean_abs) {
        if (chunk_peak >= kSpeechPeakThreshold || chunk_mean_abs >= kSpeechMeanAbsThreshold) {
            speech_active = true;
            idle_chunks = 0;
            return false;
        }
        if (!speech_active) {
            ++idle_chunks;
            if (idle_chunks >= kIdleCleanChunks) {
                idle_chunks = 0;
                return true;
            }
        }
        return false;
    }
};

// Format a possibly empty/spaced string as a single safe log token (no whitespace or ';').
inline void VoiceFormatLogToken(const char* src, char* dst, size_t dst_size) {
    if (!dst || dst_size == 0) return;
    if (!src) {
        dst[0] = '-';
        if (dst_size > 1) dst[1] = '\0';
        return;
    }
    while (*src == ' ' || *src == '\t' || *src == '\r' || *src == '\n') ++src;
    size_t w = 0;
    bool prev_sep = false;
    for (; *src && w + 1 < dst_size; ++src) {
        unsigned char c = static_cast<unsigned char>(*src);
        if (c == ' ' || c == '\t' || c == '\r' || c == '\n' || c == ';') {
            if (!prev_sep && w > 0) {
                dst[w++] = '_';
                prev_sep = true;
            }
        } else if (c >= 33 && c <= 126) {
            dst[w++] = static_cast<char>(c);
            prev_sep = false;
        }
    }
    while (w > 0 && dst[w - 1] == '_') --w;
    if (w == 0) {
        dst[0] = '-';
        w = 1;
    }
    dst[w] = '\0';
}

inline bool VoiceParseThresholdPercent(const char* text, int& out_percent) {
    if (!text || !*text) return false;
    unsigned n = 0;
    for (const char* p = text; *p; ++p) {
        if (*p < '0' || *p > '9') return false;
        n = n * 10 + static_cast<unsigned>(*p - '0');
        if (n > 95) return false;
    }
    if (n < 10 || n > 95) return false;
    out_percent = static_cast<int>(n);
    return true;
}
