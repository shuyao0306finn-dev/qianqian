#pragma once
#include <stdint.h>
#include <stddef.h>
#include <cstdio>
#include <cstring>
#include <string>

// ============================================================================
// CrabAlarmManager (A81):
// Local countdown timer & Asia/Shanghai wall-clock alarm scheduler for ESP32-S3.
// Pure C++17, zero ESP-IDF dependencies so it is 100% host unit-tested.
//
// Features:
// - Up to 8 concurrent timers/alarms.
// - Countdown timers (5s .. 86400s) work even before NTP wall-clock sync.
// - Wall-clock alarms (00:00 .. 23:59) use synced Asia/Shanghai time; if the
//   requested time today has already passed, schedules automatically for tomorrow.
// - Ringing state emits up to 4 audible chime pulses spaced 1500ms apart while
//   holding FACE_CHECKIN(17), then auto-clears cleanly unless dismissed earlier
//   by stop_now / wake word / cancel_alarm.
// ============================================================================

struct CrabAlarmSlot {
    uint32_t id = 0;
    bool active = false;
    bool is_wall_clock = false;
    uint64_t trigger_ms = 0;
    int64_t trigger_epoch_sec = 0;
    uint8_t hour = 0;
    uint8_t minute = 0;
    char label[48] = {0};
};

struct CrabAlarmPollResult {
    bool fired_now = false;
    bool should_chime = false;
    bool ringing = false;
    uint32_t fired_id = 0;
    char fired_label[48] = {0};
};

class CrabAlarmManager {
public:
    static constexpr size_t kMaxAlarms = 8;
    static constexpr uint32_t kMinDelaySec = 5;
    static constexpr uint32_t kMaxDelaySec = 86400;
    static constexpr int64_t kMinValidEpoch = 1735689600LL;  // 2025-01-01 00:00:00 UTC
    static constexpr uint32_t kRingPulses = 4;
    static constexpr uint64_t kRingIntervalMs = 1500;
    static constexpr uint64_t kRingTailHoldMs = 2000;

    void Init() {
        for (size_t i = 0; i < kMaxAlarms; ++i) {
            slots_[i] = CrabAlarmSlot{};
        }
        next_id_ = 1;
        ringing_ = false;
        ring_pulses_left_ = 0;
        next_pulse_ms_ = 0;
        ring_end_ms_ = 0;
        last_fired_id_ = 0;
        last_fired_label_[0] = '\0';
    }

    bool ScheduleCountdown(uint32_t delay_seconds, const char* label, uint64_t now_ms, uint32_t* out_id) {
        if (delay_seconds < kMinDelaySec || delay_seconds > kMaxDelaySec) {
            return false;
        }
        CrabAlarmSlot* slot = FindFreeSlot();
        if (!slot) return false;

        slot->id = next_id_++;
        slot->active = true;
        slot->is_wall_clock = false;
        slot->trigger_ms = now_ms + static_cast<uint64_t>(delay_seconds) * 1000ULL;
        slot->trigger_epoch_sec = 0;
        slot->hour = 0;
        slot->minute = 0;
        CopySanitizedLabel(slot->label, sizeof(slot->label), label);
        if (out_id) *out_id = slot->id;
        return true;
    }

    bool ScheduleWallClock(int hour, int minute, const char* label,
                           int64_t now_epoch_sec, int local_hour, int local_minute, int local_second,
                           uint32_t* out_id, uint32_t* out_delay_sec) {
        if (now_epoch_sec < kMinValidEpoch) return false;
        if (hour < 0 || hour > 23 || minute < 0 || minute > 59) return false;
        if (local_hour < 0 || local_hour > 23 || local_minute < 0 || local_minute > 59 ||
            local_second < 0 || local_second > 60) {
            return false;
        }
        CrabAlarmSlot* slot = FindFreeSlot();
        if (!slot) return false;

        int cur_sec_of_day = local_hour * 3600 + local_minute * 60 + (local_second > 59 ? 59 : local_second);
        int target_sec_of_day = hour * 3600 + minute * 60;
        int delta = target_sec_of_day - cur_sec_of_day;
        if (delta <= 0) {
            delta += 86400;
        }

        slot->id = next_id_++;
        slot->active = true;
        slot->is_wall_clock = true;
        slot->trigger_ms = 0;
        slot->trigger_epoch_sec = now_epoch_sec + static_cast<int64_t>(delta);
        slot->hour = static_cast<uint8_t>(hour);
        slot->minute = static_cast<uint8_t>(minute);
        CopySanitizedLabel(slot->label, sizeof(slot->label), label);
        if (out_id) *out_id = slot->id;
        if (out_delay_sec) *out_delay_sec = static_cast<uint32_t>(delta);
        return true;
    }

    // id == 0 cancels ALL active alarms and dismisses ringing.
    // id > 0 cancels matching alarm (and dismisses ringing if it matches last_fired_id_).
    uint32_t Cancel(uint32_t id) {
        uint32_t count = 0;
        if (id == 0) {
            for (size_t i = 0; i < kMaxAlarms; ++i) {
                if (slots_[i].active) {
                    slots_[i].active = false;
                    ++count;
                }
            }
            if (ringing_) {
                DismissRinging();
                if (count == 0) count = 1;
            }
            return count;
        }
        for (size_t i = 0; i < kMaxAlarms; ++i) {
            if (slots_[i].active && slots_[i].id == id) {
                slots_[i].active = false;
                ++count;
            }
        }
        if (ringing_ && last_fired_id_ == id) {
            DismissRinging();
            if (count == 0) count = 1;
        }
        return count;
    }

    void DismissRinging() {
        ringing_ = false;
        ring_pulses_left_ = 0;
        next_pulse_ms_ = 0;
        ring_end_ms_ = 0;
    }

    CrabAlarmPollResult Poll(uint64_t now_ms, int64_t now_epoch_sec) {
        CrabAlarmPollResult res{};
        for (size_t i = 0; i < kMaxAlarms; ++i) {
            CrabAlarmSlot& s = slots_[i];
            if (!s.active) continue;
            bool due = false;
            if (s.is_wall_clock) {
                due = (now_epoch_sec >= kMinValidEpoch && now_epoch_sec >= s.trigger_epoch_sec);
            } else {
                due = (now_ms >= s.trigger_ms);
            }
            if (due) {
                s.active = false;
                ringing_ = true;
                ring_pulses_left_ = kRingPulses;
                next_pulse_ms_ = now_ms;
                ring_end_ms_ = now_ms + (kRingPulses - 1) * kRingIntervalMs + kRingTailHoldMs;
                last_fired_id_ = s.id;
                std::strncpy(last_fired_label_, s.label, sizeof(last_fired_label_) - 1);
                last_fired_label_[sizeof(last_fired_label_) - 1] = '\0';
                res.fired_now = true;
                res.fired_id = s.id;
                std::strncpy(res.fired_label, s.label, sizeof(res.fired_label) - 1);
                res.fired_label[sizeof(res.fired_label) - 1] = '\0';
                break;  // Fire one per tick cleanly
            }
        }

        if (ringing_) {
            if (ring_pulses_left_ > 0 && now_ms >= next_pulse_ms_) {
                res.should_chime = true;
                --ring_pulses_left_;
                next_pulse_ms_ = now_ms + kRingIntervalMs;
                if (ring_pulses_left_ == 0) {
                    ring_end_ms_ = now_ms + kRingTailHoldMs;
                }
                if (res.fired_id == 0) {
                    res.fired_id = last_fired_id_;
                    std::strncpy(res.fired_label, last_fired_label_, sizeof(res.fired_label) - 1);
                    res.fired_label[sizeof(res.fired_label) - 1] = '\0';
                }
            } else if (ring_pulses_left_ == 0 && now_ms >= ring_end_ms_) {
                DismissRinging();
            }
        }

        res.ringing = ringing_;
        return res;
    }

    uint32_t ActiveCount() const {
        uint32_t count = 0;
        for (size_t i = 0; i < kMaxAlarms; ++i) {
            if (slots_[i].active) ++count;
        }
        return count;
    }

    bool IsRinging() const { return ringing_; }
    uint32_t LastFiredId() const { return last_fired_id_; }
    const char* LastFiredLabel() const { return last_fired_label_; }

    std::string FormatListJson(uint64_t now_ms, int64_t now_epoch_sec) const {
        std::string out = "{\"active_count\":";
        out += std::to_string(ActiveCount());
        out += ",\"ringing\":";
        out += ringing_ ? "true" : "false";
        out += ",\"alarms\":[";
        bool first = true;
        for (size_t i = 0; i < kMaxAlarms; ++i) {
            const CrabAlarmSlot& s = slots_[i];
            if (!s.active) continue;
            if (!first) out += ",";
            first = false;
            int64_t rem = 0;
            if (s.is_wall_clock) {
                rem = (now_epoch_sec >= kMinValidEpoch && s.trigger_epoch_sec > now_epoch_sec)
                          ? (s.trigger_epoch_sec - now_epoch_sec)
                          : 0;
            } else {
                rem = (s.trigger_ms > now_ms) ? static_cast<int64_t>((s.trigger_ms - now_ms + 999ULL) / 1000ULL) : 0;
            }
            char item[180];
            if (s.is_wall_clock) {
                std::snprintf(item, sizeof(item),
                              "{\"id\":%lu,\"type\":\"alarm\",\"time\":\"%02u:%02u\",\"remaining_sec\":%lld,\"label\":\"%s\"}",
                              static_cast<unsigned long>(s.id),
                              static_cast<unsigned>(s.hour),
                              static_cast<unsigned>(s.minute),
                              static_cast<long long>(rem),
                              s.label);
            } else {
                std::snprintf(item, sizeof(item),
                              "{\"id\":%lu,\"type\":\"timer\",\"remaining_sec\":%lld,\"label\":\"%s\"}",
                              static_cast<unsigned long>(s.id),
                              static_cast<long long>(rem),
                              s.label);
            }
            out += item;
        }
        out += "]}";
        return out;
    }

private:
    CrabAlarmSlot* FindFreeSlot() {
        for (size_t i = 0; i < kMaxAlarms; ++i) {
            if (!slots_[i].active) return &slots_[i];
        }
        return nullptr;
    }

    static void CopySanitizedLabel(char* dst, size_t dst_size, const char* src) {
        if (!dst || dst_size == 0) return;
        if (!src || !*src) {
            std::strncpy(dst, "reminder", dst_size - 1);
            dst[dst_size - 1] = '\0';
            return;
        }
        size_t w = 0;
        for (size_t r = 0; src[r] != '\0' && w + 1 < dst_size; ++r) {
            char c = src[r];
            if (c == '"' || c == '\\' || c == '\n' || c == '\r') {
                c = ' ';
            }
            dst[w++] = c;
        }
        dst[w] = '\0';
    }

    CrabAlarmSlot slots_[kMaxAlarms]{};
    uint32_t next_id_ = 1;
    bool ringing_ = false;
    uint32_t ring_pulses_left_ = 0;
    uint64_t next_pulse_ms_ = 0;
    uint64_t ring_end_ms_ = 0;
    uint32_t last_fired_id_ = 0;
    char last_fired_label_[48] = {0};
};
