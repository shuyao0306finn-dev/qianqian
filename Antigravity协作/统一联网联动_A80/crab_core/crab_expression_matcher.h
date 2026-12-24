#pragma once
#include <stdint.h>
#include <stddef.h>
#include <cstring>
#include <cctype>

#include "crab_faces.h"

// ============================================================================
// CrabExpressionMatcher (A81):
// 1. Resolves ALL 24 expressive CrabFaceId (6..29) from English names,
//    FACE_* enum names, or Chinese keywords (strictly rejecting 0..5 hardware states).
// 2. Matches user-spoken Chinese STT sentences so saying corresponding phrases
//    (e.g. "做个星星眼", "敲代码表情", "假装生气", "开派对", "比个心")
//    reliably triggers the matching S2 OLED expression even if the cloud model
//    only returns "neutral".
// ============================================================================

inline const char* CrabFaceIdName(CrabFaceId id) {
    switch (id) {
        case FACE_IDLE:     return "FACE_IDLE";
        case FACE_WAKE:     return "FACE_WAKE";
        case FACE_LISTEN:   return "FACE_LISTEN";
        case FACE_THINK:    return "FACE_THINK";
        case FACE_TALK:     return "FACE_TALK";
        case FACE_ERROR:    return "FACE_ERROR";
        case FACE_HAPPY:    return "FACE_HAPPY";
        case FACE_WINK:     return "FACE_WINK";
        case FACE_LAUGH:    return "FACE_LAUGH";
        case FACE_LOVE:     return "FACE_LOVE";
        case FACE_STARRY:   return "FACE_STARRY";
        case FACE_PLAYFUL:  return "FACE_PLAYFUL";
        case FACE_CALM:     return "FACE_CALM";
        case FACE_FOCUS:    return "FACE_FOCUS";
        case FACE_SURE:     return "FACE_SURE";
        case FACE_SERIOUS:  return "FACE_SERIOUS";
        case FACE_CURIOUS:  return "FACE_CURIOUS";
        case FACE_CHECKIN:  return "FACE_CHECKIN";
        case FACE_SURPRISE: return "FACE_SURPRISE";
        case FACE_SHY:      return "FACE_SHY";
        case FACE_ANGRY:    return "FACE_ANGRY";
        case FACE_COMFORT:  return "FACE_COMFORT";
        case FACE_SLEEP:    return "FACE_SLEEP";
        case FACE_PARTY:    return "FACE_PARTY";
        case FACE_TEARY:    return "FACE_TEARY";
        case FACE_CRY:      return "FACE_CRY";
        case FACE_SWEAT:    return "FACE_SWEAT";
        case FACE_DIZZY:    return "FACE_DIZZY";
        case FACE_CODING:   return "FACE_CODING";
        case FACE_COFFEE:   return "FACE_COFFEE";
        default:            return "FACE_UNKNOWN";
    }
}

namespace crab_expr_detail {

inline bool EqAsciiCI(const char* a, const char* b) {
    if (!a || !b) return false;
    while (*a && *b) {
        unsigned char ca = static_cast<unsigned char>(*a++);
        unsigned char cb = static_cast<unsigned char>(*b++);
        if (std::tolower(ca) != std::tolower(cb)) return false;
    }
    return *a == '\0' && *b == '\0';
}

inline bool Contains(const char* haystack, const char* needle) {
    return haystack && needle && *needle && std::strstr(haystack, needle) != nullptr;
}

}  // namespace crab_expr_detail

// Resolves explicit expression parameter (English / FACE_* / Chinese) to FACE_6..29.
// Returns FACE_COUNT if unrecognized or if trying to forge device states 0..5.
inline CrabFaceId CrabResolveExpressionName(const char* expr) {
    using crab_expr_detail::EqAsciiCI;
    using crab_expr_detail::Contains;
    if (!expr || !*expr) return FACE_COUNT;

    // Reject hardware state forging explicitly
    if (EqAsciiCI(expr, "idle") || EqAsciiCI(expr, "wake") || EqAsciiCI(expr, "listen") ||
        EqAsciiCI(expr, "think") || EqAsciiCI(expr, "talk") || EqAsciiCI(expr, "error") ||
        EqAsciiCI(expr, "FACE_IDLE") || EqAsciiCI(expr, "FACE_WAKE") || EqAsciiCI(expr, "FACE_LISTEN") ||
        EqAsciiCI(expr, "FACE_THINK") || EqAsciiCI(expr, "FACE_TALK") || EqAsciiCI(expr, "FACE_ERROR")) {
        return FACE_COUNT;
    }

    struct NameEntry {
        const char* key;
        CrabFaceId face;
    };
    static constexpr NameEntry kExactTable[] = {
        {"happy", FACE_HAPPY},         {"FACE_HAPPY", FACE_HAPPY},
        {"wink", FACE_WINK},           {"winking", FACE_WINK},       {"FACE_WINK", FACE_WINK},
        {"laugh", FACE_LAUGH},         {"laughing", FACE_LAUGH},     {"FACE_LAUGH", FACE_LAUGH},
        {"love", FACE_LOVE},           {"loving", FACE_LOVE},        {"kissy", FACE_LOVE},       {"FACE_LOVE", FACE_LOVE},
        {"starry", FACE_STARRY},       {"delicious", FACE_STARRY},   {"FACE_STARRY", FACE_STARRY},
        {"playful", FACE_PLAYFUL},     {"funny", FACE_PLAYFUL},      {"silly", FACE_PLAYFUL},    {"FACE_PLAYFUL", FACE_PLAYFUL},
        {"calm", FACE_CALM},           {"FACE_CALM", FACE_CALM},
        {"focus", FACE_FOCUS},         {"FACE_FOCUS", FACE_FOCUS},
        {"sure", FACE_SURE},           {"cool", FACE_SURE},          {"confident", FACE_SURE},   {"FACE_SURE", FACE_SURE},
        {"serious", FACE_SERIOUS},     {"FACE_SERIOUS", FACE_SERIOUS},
        {"curious", FACE_CURIOUS},     {"thinking", FACE_CURIOUS},   {"FACE_CURIOUS", FACE_CURIOUS},
        {"checkin", FACE_CHECKIN},     {"reminder", FACE_CHECKIN},   {"FACE_CHECKIN", FACE_CHECKIN},
        {"surprise", FACE_SURPRISE},   {"surprised", FACE_SURPRISE}, {"FACE_SURPRISE", FACE_SURPRISE},
        {"shy", FACE_SHY},             {"embarrassed", FACE_SHY},    {"FACE_SHY", FACE_SHY},
        {"angry", FACE_ANGRY},         {"FACE_ANGRY", FACE_ANGRY},
        {"comfort", FACE_COMFORT},     {"FACE_COMFORT", FACE_COMFORT},
        {"sleep", FACE_SLEEP},         {"sleepy", FACE_SLEEP},       {"FACE_SLEEP", FACE_SLEEP},
        {"party", FACE_PARTY},         {"celebrate", FACE_PARTY},    {"FACE_PARTY", FACE_PARTY},
        {"teary", FACE_TEARY},         {"sad", FACE_TEARY},          {"FACE_TEARY", FACE_TEARY},
        {"cry", FACE_CRY},             {"crying", FACE_CRY},         {"FACE_CRY", FACE_CRY},
        {"sweat", FACE_SWEAT},         {"confused", FACE_SWEAT},     {"FACE_SWEAT", FACE_SWEAT},
        {"dizzy", FACE_DIZZY},         {"shocked", FACE_DIZZY},      {"FACE_DIZZY", FACE_DIZZY},
        {"coding", FACE_CODING},       {"code", FACE_CODING},        {"FACE_CODING", FACE_CODING},
        {"coffee", FACE_COFFEE},       {"relaxed", FACE_COFFEE},     {"FACE_COFFEE", FACE_COFFEE},
    };
    for (const auto& e : kExactTable) {
        if (EqAsciiCI(expr, e.key)) return e.face;
    }

    // Chinese name / keyword lookup (most specific first)
    struct ZhEntry {
        const char* kw;
        CrabFaceId face;
    };
    static constexpr ZhEntry kZhTable[] = {
        {"\xE6\x98\x9F\xE6\x98\x9F\xE7\x9C\xBC", FACE_STARRY},   // 星星眼
        {"\xE6\x98\x9F\xE6\x98\x9F", FACE_STARRY},               // 星星
        {"\xE5\xB4\x87\xE6\x8B\x9C", FACE_STARRY},               // 崇拜
        {"\xE6\x95\xB2\xE4\xBB\xA3\xE7\xA0\x81", FACE_CODING},   // 敲代码
        {"\xE5\x86\x99\xE4\xBB\xA3\xE7\xA0\x81", FACE_CODING},   // 写代码
        {"\xE7\xBC\x96\xE7\xA8\x8B", FACE_CODING},               // 编程
        {"\xE5\x92\x96\xE5\x95\xA1", FACE_COFFEE},               // 咖啡
        {"\xE6\x91\xB8\xE9\xB1\xBC", FACE_COFFEE},               // 摸鱼
        {"\xE6\x82\xA0\xE9\x97\xB2", FACE_COFFEE},               // 悠闲
        {"\xE6\xB4\xBE\xE5\xAF\xB9", FACE_PARTY},                // 派对
        {"\xE5\xBA\x86\xE7\xA5\x9D", FACE_PARTY},                // 庆祝
        {"\xE6\x81\xAD\xE5\x96\x9C", FACE_PARTY},                // 恭喜
        {"\xE5\xA4\xA7\xE5\x93\xAD", FACE_CRY},                  // 大哭
        {"\xE5\x93\xAD\xE5\x93\xAD", FACE_CRY},                  // 哭哭
        {"\xE5\x93\xAD\xE4\xBA\x86", FACE_CRY},                  // 哭了
        {"\xE6\xB3\xAA\xE7\x9C\xBC", FACE_TEARY},                // 泪眼
        {"\xE5\xA7\x94\xE5\xB1\x88", FACE_TEARY},                // 委屈
        {"\xE9\x9A\xBE\xE8\xBF\x87", FACE_TEARY},                // 难过
        {"\xE4\xBC\xA4\xE5\xBF\x83", FACE_TEARY},                // 伤心
        {"\xE5\xAE\x89\xE6\x85\xB0", FACE_COMFORT},              // 安慰
        {"\xE6\x8A\xB1\xE6\x8A\xB1", FACE_COMFORT},              // 抱抱
        {"\xE6\x91\xB8\xE6\x91\xB8\xE5\xA4\xB4", FACE_COMFORT},  // 摸摸头
        {"\xE7\x88\xB1\xE5\xBF\x83", FACE_LOVE},                 // 爱心
        {"\xE6\xAF\x94\xE5\xBF\x83", FACE_LOVE},                 // 比心
        {"\xE4\xB9\x88\xE4\xB9\x88\xE5\x93\x92", FACE_LOVE},     // 么么哒
        {"\xE7\x9C\xA8\xE7\x9C\xBC", FACE_WINK},                 // 眨眼
        {"\xE7\x9C\xA8\xE4\xB8\xAA\xE7\x9C\xBC", FACE_WINK},     // 眨个眼
        {"\xE6\x8A\x9B\xE5\xAA\x9A\xE7\x9C\xBC", FACE_WINK},     // 抛媚眼
        {"\xE5\xA4\xA7\xE7\xAC\x91", FACE_LAUGH},                // 大笑
        {"\xE5\x93\x88\xE5\x93\x88", FACE_LAUGH},                // 哈哈
        {"\xE4\xBF\x8F\xE7\x9A\xAE", FACE_PLAYFUL},              // 俏皮
        {"\xE8\xB0\x83\xE7\x9A\xAE", FACE_PLAYFUL},              // 调皮
        {"\xE5\x90\x90\xE8\x88\x8C", FACE_PLAYFUL},              // 吐舌
        {"\xE6\x90\x9E\xE6\x80\xAA", FACE_PLAYFUL},              // 搞怪
        {"\xE5\xBC\x80\xE5\xBF\x83", FACE_HAPPY},                // 开心
        {"\xE9\xAB\x98\xE5\x85\xB4", FACE_HAPPY},                // 高兴
        {"\xE7\xAC\x91\xE4\xB8\x80\xE4\xB8\xAA", FACE_HAPPY},    // 笑一个
        {"\xE7\x94\x9F\xE6\xB0\x94", FACE_ANGRY},                // 生气
        {"\xE5\x8F\x91\xE7\x81\xAB", FACE_ANGRY},                // 发火
        {"\xE6\xB0\x94\xE6\xAD\xBB", FACE_ANGRY},                // 气死
        {"\xE5\xAE\xB3\xE7\xBE\x9E", FACE_SHY},                  // 害羞
        {"\xE8\x84\xB8\xE7\xBA\xA2", FACE_SHY},                  // 脸红
        {"\xE6\x83\x8A\xE8\xAE\xB6", FACE_SURPRISE},             // 惊讶
        {"\xE5\x90\x83\xE6\x83\x8A", FACE_SURPRISE},             // 吃惊
        {"\xE9\x9C\x87\xE6\x83\x8A", FACE_SURPRISE},             // 震惊
        {"\xE6\x99\x95\xE7\x9C\xA9", FACE_DIZZY},                // 晕眩
        {"\xE5\xA4\xB4\xE6\x99\x95", FACE_DIZZY},                // 头晕
        {"\xE6\x99\x95\xE4\xBA\x86", FACE_DIZZY},                // 晕了
        {"\xE6\xB5\x81\xE6\xB1\x97", FACE_SWEAT},                // 流汗
        {"\xE6\x97\xA0\xE8\xAF\xAD", FACE_SWEAT},                // 无语
        {"\xE5\xB0\xB4\xE5\xB0\xAC", FACE_SWEAT},                // 尴尬
        {"\xE7\x8A\xAF\xE5\x9B\xB0", FACE_SLEEP},                // 犯困
        {"\xE5\xA5\xBD\xE5\x9B\xB0", FACE_SLEEP},                // 好困
        {"\xE7\x9D\xA1\xE8\xA7\x89", FACE_SLEEP},                // 睡觉
        {"\xE8\xAE\xA4\xE7\x9C\x9F", FACE_SERIOUS},              // 认真
        {"\xE4\xB8\xA5\xE8\x82\x83", FACE_SERIOUS},              // 严肃
        {"\xE9\x9D\xA0\xE8\xB0\xB1", FACE_SURE},                 // 靠谱
        {"\xE8\x87\xAA\xE4\xBF\xA1", FACE_SURE},                 // 自信
        {"\xE5\xA5\xBD\xE5\xA5\x87", FACE_CURIOUS},              // 好奇
        {"\xE4\xB8\x93\xE6\xB3\xA8", FACE_FOCUS},                // 专注
        {"\xE5\x86\xB7\xE9\x9D\x99", FACE_CALM},                 // 冷静
        {"\xE5\x85\xB3\xE5\xBF\x83", FACE_CHECKIN},              // 关心
    };
    for (const auto& z : kZhTable) {
        if (Contains(expr, z.kw)) return z.face;
    }
    return FACE_COUNT;
}

// Matches a user-spoken Chinese STT sentence directly to an expressive face (6..29).
// Safety guard: never triggers on stop/mute/dnd control sentences or alarm-setting commands.
inline CrabFaceId CrabMatchUserExpressionSpeech(const char* stt_text) {
    using crab_expr_detail::Contains;
    if (!stt_text || !*stt_text) return FACE_COUNT;

    // Never hijack P0 stop / dnd / alarm-setting / volume commands
    if (Contains(stt_text, "\xE9\x97\xAD\xE5\x98\xB4") ||  // 闭嘴
        Contains(stt_text, "\xE5\x88\xAB\xE8\xAF\xB4") ||  // 别说
        Contains(stt_text, "\xE5\x8B\xBF\xE6\x89\xB0") ||  // 勿扰
        Contains(stt_text, "\xE9\x97\xB9\xE9\x92\x9F") ||  // 闹钟
        Contains(stt_text, "\xE5\x80\x92\xE8\xAE\xA1\xE6\x97\xB6") ||  // 倒计时
        Contains(stt_text, "\xE9\x9F\xB3\xE9\x87\x8F")) {  // 音量
        return FACE_COUNT;
    }

    // Check explicit expression cues or unmistakable emotional phrases
    return CrabResolveExpressionName(stt_text);
}
