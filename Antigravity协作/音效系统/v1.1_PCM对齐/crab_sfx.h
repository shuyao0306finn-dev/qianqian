// 小螃蟹 Clawd 风格 8-bit 互动音效合成表 v1.1（试听与 S3 16kHz 16-bit PCM 统一算法版）
// 编写：安安（Antigravity协作/音效系统/v1.1_PCM对齐） · 2026-12-05
// 变更说明（响应协作 55）：
//   1. 统一网页试听、WAV 导出与 C++ renderPcm() 为同一套合成公式（以用户定版试听风格为基准）：
//      - 混合权重：三角波 0.78 + 方波 0.24（方波单模式 0.65，三角波单模式 1.00）
//      - 基础峰值余量：0.45（最终乘 gain 与音符力度，避免削波）
//      - 包络：8ms 线性起音（上限 20% 音符长）+ 25ms 指数收音（上限 35% 音符长，底噪 -80dB / 0.0001）
//      - 采样长度与量化：统一使用四舍五入（lroundf）并限幅至 [-32767, 32767]
//   2. 配置覆盖统一采用 #define 宏（在 #include "crab_sfx.h" 之前定义，避免 constexpr 与同名宏冲突）
//   3. 16 套音效枚举（0..15）与全部 66 条音符表相对冻结 v1 保持 100% 一致；不改动冻结 v1 快照
// 状态：离线源码与仿真对齐版，尚未在 ESP-IDF 编译或于 S3 4Ω/3W 喇叭实测。
// 注意：CrabSfxId (0..15) 与 CrabFaceId (0..29) 属于不同名称空间，禁止直接混传。

#pragma once
#include <stdint.h>
#include <stddef.h>
#include <math.h>

enum CrabSfxWave : int {
  SFX_WAVE_HYBRID   = 0, // 混合芯片音（三角波 0.78 + 方波 0.24）
  SFX_WAVE_SQUARE   = 1, // 经典 8-bit 方波（0.65）
  SFX_WAVE_TRIANGLE = 2, // 柔和三角波（1.00）
};

// 可在 #include "crab_sfx.h" 之前通过 #define 覆盖以下默认定版参数：
#ifndef CRAB_SFX_WAVE
#define CRAB_SFX_WAVE SFX_WAVE_HYBRID
#endif
#ifndef CRAB_SFX_PITCH_SEMI
#define CRAB_SFX_PITCH_SEMI 1
#endif
#ifndef CRAB_SFX_TEMPO
#define CRAB_SFX_TEMPO 1.05f
#endif
#ifndef CRAB_SFX_GAIN
#define CRAB_SFX_GAIN 0.45f
#endif

enum CrabSfxId : uint8_t {
  SFX_BOOT     = 0,  // 开机元气启动
  SFX_WAKE     = 1,  // 唤醒叮咚
  SFX_LISTEN   = 2,  // 开始聆听
  SFX_THINK    = 3,  // Clawd 思考嘀嗒
  SFX_ERROR    = 4,  // 断网故障提示
  SFX_HAPPY    = 5,  // 开心雀跃
  SFX_WINK     = 6,  // 俏皮 Wink
  SFX_LAUGH    = 7,  // 欢脱大笑
  SFX_LOVE     = 8,  // 甜暖心动
  SFX_PARTY    = 9,  // 里程碑烟花号角
  SFX_CALM     = 10, // 切入理性冷静态
  SFX_SURE     = 11, // 确认收到 ✓
  SFX_SERIOUS  = 12, // 冷静提醒 !
  SFX_CHECKIN  = 13, // 主动关心轻敲门
  SFX_TEARY    = 14, // 委屈眼泪下滑音
  SFX_SURPRISE = 15, // 惊讶上挑三音
  SFX_COUNT    = 16
};

struct CrabSfxNote {
  uint16_t freqHz;   // 0 = 休止符
  uint16_t durMs;    // 音符时长 ms
  uint8_t  velPct;   // 相对力度 0..100
};

struct CrabSfxSeq {
  const CrabSfxNote* notes;
  uint8_t count;
};

namespace crab_sfx_tables {
  static constexpr CrabSfxNote kBoot[]     = {{523,90,80},{659,90,85},{784,90,90},{1047,180,100}};
  static constexpr CrabSfxNote kWake[]     = {{784,75,85},{0,20,0},{1047,140,100}};
  static constexpr CrabSfxNote kListen[]   = {{659,60,70},{880,95,85}};
  static constexpr CrabSfxNote kThink[]    = {{587,55,55},{0,65,0},{740,55,55},{0,65,0},{880,70,60}};
  static constexpr CrabSfxNote kError[]    = {{392,130,85},{0,35,0},{294,220,90}};
  static constexpr CrabSfxNote kHappy[]    = {{523,65,80},{659,65,85},{784,65,90},{1047,110,100},{0,25,0},{784,70,80},{1047,140,95}};
  static constexpr CrabSfxNote kWink[]     = {{880,60,80},{1175,115,95}};
  static constexpr CrabSfxNote kLaugh[]    = {{784,55,85},{988,55,90},{0,25,0},{880,55,85},{1047,55,95},{0,25,0},{988,55,85},{1319,110,100}};
  static constexpr CrabSfxNote kLove[]     = {{659,95,75},{831,95,85},{988,95,90},{1319,200,95}};
  static constexpr CrabSfxNote kParty[]    = {{523,80,85},{659,80,90},{784,80,95},{1047,150,100},{0,40,0},{784,80,90},{1047,260,100}};
  static constexpr CrabSfxNote kCalm[]     = {{440,95,70},{0,30,0},{587,130,75}};
  static constexpr CrabSfxNote kSure[]     = {{698,65,80},{0,20,0},{932,120,90}};
  static constexpr CrabSfxNote kSerious[]  = {{587,90,80},{0,60,0},{587,110,85}};
  static constexpr CrabSfxNote kCheckin[]  = {{587,80,65},{0,30,0},{740,80,70},{0,30,0},{880,140,75}};
  static constexpr CrabSfxNote kTeary[]    = {{740,100,75},{659,100,70},{587,120,65},{494,210,60}};
  static constexpr CrabSfxNote kSurprise[] = {{523,50,80},{784,50,90},{1319,130,100}};

  static constexpr CrabSfxSeq kAll[SFX_COUNT] = {
    {kBoot, 4}, {kWake, 3}, {kListen, 2}, {kThink, 5}, {kError, 3},
    {kHappy, 7}, {kWink, 2}, {kLaugh, 8}, {kLove, 4}, {kParty, 7},
    {kCalm, 3}, {kSure, 3}, {kSerious, 3}, {kCheckin, 5}, {kTeary, 4}, {kSurprise, 3}
  };
}

// 轻量流式 PCM 渲染器：按块输出 16kHz 16-bit 单声道样本，由 S3 统一音频拥有者调度输出
class CrabSfxPlayer {
public:
  static constexpr uint32_t SAMPLE_RATE = 16000;
  static constexpr float    BASE_PEAK   = 0.45f;
  static constexpr float    HYBRID_TRI  = 0.78f;
  static constexpr float    HYBRID_SQ   = 0.24f;
  static constexpr float    SQUARE_GAIN = 0.65f;
  static constexpr float    EXP_DECAY_K = 9.21034037f; // -ln(0.0001), 对应指数收音至 0.0001

  void start(CrabSfxId id) {
    if (id >= SFX_COUNT) return;
    seq_ = crab_sfx_tables::kAll[id];
    noteIdx_ = 0;
    sampleInNote_ = 0;
    active_ = (seq_.count > 0);
  }

  void stop() {
    active_ = false;
    noteIdx_ = 0;
    sampleInNote_ = 0;
  }

  bool isPlaying() const { return active_; }

  // 填充最多 maxSamples 个 16-bit PCM 样本，返回实际写入数量
  size_t renderPcm(int16_t* out, size_t maxSamples) {
    size_t written = 0;
    const float pitchScale = powf(2.0f, static_cast<float>(CRAB_SFX_PITCH_SEMI) / 12.0f);
    while (active_ && written < maxSamples) {
      const CrabSfxNote& n = seq_.notes[noteIdx_];
      long roundedSamples = lroundf((static_cast<float>(n.durMs) / 1000.0f / static_cast<float>(CRAB_SFX_TEMPO)) * static_cast<float>(SAMPLE_RATE));
      uint32_t noteSamples = (roundedSamples < 1L) ? 1u : static_cast<uint32_t>(roundedSamples);

      if (sampleInNote_ >= noteSamples) {
        noteIdx_++;
        sampleInNote_ = 0;
        if (noteIdx_ >= seq_.count) { active_ = false; break; }
        continue;
      }

      float s = 0.0f;
      if (n.freqHz > 0) {
        const float f = static_cast<float>(n.freqHz) * pitchScale;
        const float ph = fmodf(static_cast<float>(sampleInNote_) * f / static_cast<float>(SAMPLE_RATE), 1.0f);
        const float tri = 4.0f * fabsf(ph - 0.5f) - 1.0f;
        const float sq  = (ph < 0.5f) ? 1.0f : -1.0f;

        const float raw = (CRAB_SFX_WAVE == SFX_WAVE_HYBRID) ? (tri * HYBRID_TRI + sq * HYBRID_SQ)
                        : ((CRAB_SFX_WAVE == SFX_WAVE_SQUARE) ? (sq * SQUARE_GAIN) : tri);

        uint32_t atk = static_cast<uint32_t>(lroundf(static_cast<float>(SAMPLE_RATE) * 0.008f)); // 8ms
        uint32_t maxAtk = noteSamples / 5u; // 20%
        if (atk > maxAtk) atk = maxAtk;
        if (atk < 1u) atk = 1u;

        uint32_t rel = static_cast<uint32_t>(lroundf(static_cast<float>(SAMPLE_RATE) * 0.025f)); // 25ms
        uint32_t maxRel = static_cast<uint32_t>(static_cast<float>(noteSamples) * 0.35f);       // 35%
        if (rel > maxRel) rel = maxRel;
        if (rel < 1u) rel = 1u;

        float env = 1.0f;
        if (sampleInNote_ < atk) {
          env = static_cast<float>(sampleInNote_) / static_cast<float>(atk);
        } else if (sampleInNote_ >= noteSamples - rel) {
          const float u = static_cast<float>(sampleInNote_ - (noteSamples - rel)) / static_cast<float>(rel);
          env = expf(-EXP_DECAY_K * u);
        }

        s = raw * env * (static_cast<float>(n.velPct) / 100.0f) * static_cast<float>(CRAB_SFX_GAIN) * BASE_PEAK;
      }

      long pcm = lroundf(s * 32767.0f);
      if (pcm > 32767L) pcm = 32767L;
      if (pcm < -32767L) pcm = -32767L;
      out[written++] = static_cast<int16_t>(pcm);
      sampleInNote_++;
    }
    return written;
  }

private:
  CrabSfxSeq seq_{nullptr, 0};
  uint8_t noteIdx_ = 0;
  uint32_t sampleInNote_ = 0;
  bool active_ = false;
};
