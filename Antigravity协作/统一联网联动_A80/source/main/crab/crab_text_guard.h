#pragma once
#include <stddef.h>
#include <stdint.h>
#include <string>

// ============================================================================
// CrabTextGuard (A80): Lightweight C++17 runtime sanitizer & motion guardrail.
//
// 1. Strips theatrical stage-direction parentheticals like （挥挥大钳子）,
//    (歪头), 【害羞地歪头】, *轻轻点头* and Markdown markers (*, `, #) while
//    preserving genuine technical parentheses like (TX=9, RX=10) and (5V±1%).
// 2. Hardcodes motion_approval_status = ALL_DISABLED_UNTIL_MECHANICAL_SIGN_OFF
//    so any semantic motion intent safely degrades to ACT_NONE.
// ============================================================================

namespace crab_text_guard_detail {

static constexpr const char* kStageKeywords[] = {
    "挥", "举", "眨", "歪头", "点头", "摇头", "探头", "瞪", "眯", "笑",
    "哭", "轻拍", "蹦", "跳", "晃", "叹气", "小声", "奶凶", "害羞", "红晕",
    "大钳", "钳子", "蟹钳", "动作", "音效", "表情", "停顿", "靠近", "鞠躬", "转身"
};

inline bool ContainsStageKeyword(const std::string& s) {
    for (const char* kw : kStageKeywords) {
        if (s.find(kw) != std::string::npos) return true;
    }
    return false;
}

inline void StripBracketPairs(std::string& text, const char* open_tok, const char* close_tok) {
    const size_t olen = std::char_traits<char>::length(open_tok);
    const size_t clen = std::char_traits<char>::length(close_tok);
    size_t pos = 0;
    while (pos < text.size()) {
        size_t o = text.find(open_tok, pos);
        if (o == std::string::npos) break;
        size_t c = text.find(close_tok, o + olen);
        if (c == std::string::npos) break;
        std::string inner = text.substr(o + olen, c - (o + olen));
        // Only treat reasonably short brackets (<= 72 UTF-8 bytes) with stage keywords as theatrical cues
        if (inner.size() <= 72 && ContainsStageKeyword(inner)) {
            text.erase(o, (c + clen) - o);
            pos = o;
        } else {
            pos = c + clen;
        }
    }
}

}  // namespace crab_text_guard_detail

inline std::string CrabSanitizeSpokenText(const char* raw, bool suppress_speech) {
    if (suppress_speech || !raw || !*raw) return std::string();
    std::string out(raw);

    // 1. Strip theatrical stage directions in Chinese/ASCII/corner brackets and *asterisks*
    crab_text_guard_detail::StripBracketPairs(out, "\xEF\xBC\x88", "\xEF\xBC\x89");  // （ ）
    crab_text_guard_detail::StripBracketPairs(out, "\xE3\x80\x90", "\xE3\x80\x91");  // 【 】
    crab_text_guard_detail::StripBracketPairs(out, "(", ")");
    crab_text_guard_detail::StripBracketPairs(out, "*", "*");

    // 2. Remove Markdown formatting chars (` and *) without losing technical text
    std::string clean;
    clean.reserve(out.size());
    for (size_t i = 0; i < out.size(); ++i) {
        char ch = out[i];
        if (ch == '`' || ch == '*') continue;
        // Strip leading markdown heading '#'
        if (ch == '#' && (clean.empty() || clean.back() == '\n')) continue;
        clean.push_back(ch);
    }

    // 3. Trim leading/trailing spaces and collapse double spaces
    std::string final_out;
    final_out.reserve(clean.size());
    bool prev_space = true;
    for (char ch : clean) {
        bool is_sp = (ch == ' ' || ch == '\t');
        if (is_sp && prev_space) continue;
        final_out.push_back(ch);
        prev_space = is_sp;
    }
    while (!final_out.empty() && (final_out.back() == ' ' || final_out.back() == '\t')) {
        final_out.pop_back();
    }
    return final_out;
}

struct CrabMotionGateResult {
    bool approved = false;
    bool executed = false;
    const char* degraded_to = "ACT_NONE";
    const char* reason = "ALL_DISABLED_UNTIL_MECHANICAL_SIGN_OFF";
};

inline CrabMotionGateResult CrabEvaluateMotionIntent(const char* intent_name) {
    (void)intent_name;
    // Per 交互总表 v1.1 & 协作/82: mechanical walking/waving not signed off yet.
    CrabMotionGateResult res{};
    res.approved = false;
    res.executed = false;
    res.degraded_to = "ACT_NONE";
    res.reason = "ALL_DISABLED_UNTIL_MECHANICAL_SIGN_OFF";
    return res;
}
