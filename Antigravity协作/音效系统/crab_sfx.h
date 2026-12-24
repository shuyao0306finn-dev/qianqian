// 小螃蟹 Clawd 风格 8-bit 互动音效合成表（ESP32-S3 16kHz 16-bit PCM 可直接接入版）
// 编写：安安（Antigravity协作/音效系统） · 2026-12-04
// 硬件适配：亚博 ESP32-S3 N16R8 套件板载功放 + 4Ω/3W 喇叭（350Hz–3500Hz 黄金清晰频段）
// 特点：纯音符表 + 轻量实时 PCM 合成，全部 16 套提示音仅占约 2 KB Flash，无需存大体积音频文件。
// 状态：离线源码草案，尚未在 ESP-IDF 编译或于 S3 喇叭实测。

#pragma once
#include <stdint.h>
#include <stddef.h>
#include <math.h>

enum CrabSfxWave : int {
  SFX_WAVE_HYBRID   = 0, // 混合芯片音（三角波 + 轻方波泛音，清脆温润）
  SFX_WAVE_SQUARE   = 1, // 经典 8-bit 方波
  SFX_WAVE_TRIANGLE = 2, // 柔和三角波
};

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

// 轻量流式 PCM 渲染器：按块输出 16-bit 单声道采样，直接送给 S3 I2S 音频播放口
class CrabSfxPlayer {
public:
  static constexpr uint32_t SAMPLE_RATE = 16000;

  void start(CrabSfxId id) {
    if (id >= SFX_COUNT) return;
    seq_ = crab_sfx_tables::kAll[id];
    noteIdx_ = 0;
    sampleInNote_ = 0;
    active_ = (seq_.count > 0);
  }

  void stop() { active_ = false; }
  bool isPlaying() const { return active_; }

  // 填充最多 maxSamples 个 16-bit PCM 样本，返回实际写入数量
  size_t renderPcm(int16_t* out, size_t maxSamples) {
    size_t written = 0;
    const float pitchScale = powf(2.0f, static_cast<float>(CRAB_SFX_PITCH_SEMI) / 12.0f);
    while (active_ && written < maxSamples) {
      const CrabSfxNote& n = seq_.notes[noteIdx_];
      uint32_t noteSamples = static_cast<uint32_t>((static_cast<float>(n.durMs) / 1000.0f / CRAB_SFX_TEMPO) * SAMPLE_RATE);
      if (noteSamples < 1u) noteSamples = 1u;

      if (sampleInNote_ >= noteSamples) {
        noteIdx_++;
        sampleInNote_ = 0;
        if (noteIdx_ >= seq_.count) { active_ = false; break; }
        continue;
      }

      float s = 0.0f;
      if (n.freqHz > 0) {
        float f = static_cast<float>(n.freqHz) * pitchScale;
        float ph = fmodf(static_cast<float>(sampleInNote_) * f / static_cast<float>(SAMPLE_RATE), 1.0f);
        float tri = 4.0f * fabsf(ph - 0.5f) - 1.0f;
        float sq = (ph < 0.5f) ? 1.0f : -1.0f;
        float raw = (CRAB_SFX_WAVE == SFX_WAVE_HYBRID) ? (tri * 0.72f + sq * 0.25f)
                  : ((CRAB_SFX_WAVE == SFX_WAVE_SQUARE) ? (sq * 0.65f) : tri);

        uint32_t atk = SAMPLE_RATE * 6u / 1000u;
        uint32_t rel = SAMPLE_RATE * 20u / 1000u;
        if (atk > noteSamples / 5u) atk = noteSamples / 5u;
        if (rel > noteSamples / 3u) rel = noteSamples / 3u;
        float env = 1.0f;
        if (atk > 0 && sampleInNote_ < atk) env = static_cast<float>(sampleInNote_) / static_cast<float>(atk);
        else if (rel > 0 && sampleInNote_ > noteSamples - rel) env = static_cast<float>(noteSamples - sampleInNote_) / static_cast<float>(rel);

        s = raw * env * (static_cast<float>(n.velPct) / 100.0f) * CRAB_SFX_GAIN * 0.85f;
      }
      int32_t pcm = static_cast<int32_t>(s * 32767.0f);
      if (pcm > 32767) pcm = 32767;
      if (pcm < -32767) pcm = -32767;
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
