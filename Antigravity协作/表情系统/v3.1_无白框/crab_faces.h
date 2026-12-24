// 小螃蟹 Clawd 风格 128x32 单色 OLED 表情引擎 v3.1（30 套表情 · 无白框版 · ESP32-S2 可直接接入）
// 编写：安安（Antigravity协作/表情系统/v3.1_无白框） · 2026-12-05
// 变更说明：基于已通过 F54 真屏验收的 v3 基线，1) CRAB_DEBUG_BORDER=false（取消四周 1px 白框）；2) 整套默认双眼放大至 16x22、内距 62px（左右各留白 17px）；3) drawHappyEye 严格左右对称加粗为 6px 阶梯弧；4) drawCrossEye 加粗为 4x4 四向对称粗叉；5) LOVE/STARRY/DIZZY 位图放大为 16x16、ANGRY 满高外扩 18x22 怒眼
// 硬件基线对齐：F16 oled-pinfix（微雪 17009 SSD1309 128x32，CLK=6, DIN=10, CS=13, DC=4, RST=2）
// 通信对齐：点点 crab_link 14 字节帧，可直接映射 FACE_SET(arg = CrabFaceId 0..29)
// 内存占用：仅 512 字节帧缓冲（4 页 × 128 列，逐字节匹配 SSD1309 页寻址）

#pragma once
#include <stdint.h>
#include <string.h>

#ifndef CRAB_EYE_W
#define CRAB_EYE_W 16
#endif
#ifndef CRAB_EYE_H
#define CRAB_EYE_H 22
#endif
#ifndef CRAB_EYE_GAP
#define CRAB_EYE_GAP 62
#endif
#ifndef CRAB_EYE_Y_OFFSET
#define CRAB_EYE_Y_OFFSET 0
#endif
#ifndef CRAB_SHOW_PROPS
#define CRAB_SHOW_PROPS true
#endif
#ifndef CRAB_MICRO_LIFE
#define CRAB_MICRO_LIFE true
#endif
#ifndef CRAB_DEBUG_BORDER
#define CRAB_DEBUG_BORDER false
#endif

enum CrabFaceId : uint8_t {
  // A. 语音交互核心 (0..5)
  FACE_IDLE     = 0,  // 待机：自然眨眼 + 偶发双连眨 + 偷看 + 呼吸
  FACE_WAKE     = 1,  // 唤醒：弹跳起身 + ✦
  FACE_LISTEN   = 2,  // 聆听：专注 + 侧边像素声波条
  FACE_THINK    = 3,  // 思考：斜视 + 中央方块思考点 + 星花
  FACE_TALK     = 4,  // 说话：活泼微弹 + 5 段语音条
  FACE_ERROR    = 5,  // 断网/异常：对称 8-bit × ×

  // B. 可爱活泼 & 欢乐 (6..11)
  FACE_HAPPY    = 6,  // 开心：8-bit 阶梯 ^ ^ + 星星
  FACE_WINK     = 7,  // 放电：左方眼 + 右 > 眨眼 + ✦
  FACE_LAUGH    = 8,  // 大笑：笑眼 + 蹦跳像素嘴
  FACE_LOVE     = 9,  // 超喜欢：跳动 8-bit 爱心眼 ♥ ♥
  FACE_STARRY   = 10, // 星星眼：闪烁四角星 ✦ ✦
  FACE_PLAYFUL  = 11, // 搞怪吐舌：眯眼 + 小方块舌头

  // C. 理性冷静 & 靠谱搭档 (12..17)
  FACE_CALM     = 12, // 冷静：压低平视 + 扫描线
  FACE_FOCUS    = 13, // 专注：窄条扫描 + [ ] 聚焦框
  FACE_SURE     = 14, // 确认：沉稳点头 + 像素 ✓
  FACE_SERIOUS  = 15, // 认真提醒：平直粗眉 + 克制 !
  FACE_CURIOUS  = 16, // 疑惑：大小眼 + ?
  FACE_CHECKIN  = 17, // 主动关心：探头靠拢 + 像素气泡

  // D. 情绪反应 & 陪伴小剧场 (18..23)
  FACE_SURPRISE = 18, // 惊讶：空心瞪眼 + 两侧 !
  FACE_SHY      = 19, // 害羞：微垂眼 + /// 红晕
  FACE_ANGRY    = 20, // 傲娇：45° 像素怒眉 + 微抖
  FACE_COMFORT  = 21, // 安慰：柔和外八眉眼 + 暖心 ♥
  FACE_SLEEP    = 22, // 困倦：扁平一条线 + zZ
  FACE_PARTY    = 23, // 庆祝：笑眼 + 像素烟花点阵

  // E. 新增趣味与委屈表情 (24..29)
  FACE_TEARY    = 24, // 委屈：含泪颤抖 + 泪珠滑落
  FACE_CRY      = 25, // 爆哭：> < 挤眼 + 滚动泪瀑
  FACE_SWEAT    = 26, // 汗颜：呆萌右瞟 + 滴落大汗
  FACE_DIZZY    = 27, // 晕乎乎：旋转 8-bit 像素漩涡
  FACE_CODING   = 28, // 搬砖：Clawd 扫屏 + 敲键盘
  FACE_COFFEE   = 29, // 摸鱼：惬意半眯 + 冒热气咖啡杯

  FACE_COUNT    = 30
};

class CrabFaceEngine {
public:
  static constexpr int WIDTH = 128;
  static constexpr int HEIGHT = 32;
  static constexpr int PAGES = 4;

  uint8_t fb[PAGES * WIDTH];

  void begin(uint32_t nowMs) {
    memset(fb, 0, sizeof(fb));
    face_ = FACE_IDLE;
    faceStartMs_ = nowMs;
    blinkStartMs_ = 0;
    blinkActive_ = false;
    doubleBlinkPending_ = false;
    nextAutoBlinkMs_ = nowMs + 2800;
    glanceDir_ = 0;
    glanceUntilMs_ = 0;
    nextAutoGlanceMs_ = nowMs + 3600;
    rng_ = 0x12345678u ^ (nowMs + 1u);
    if (rng_ == 0u) rng_ = 0x12345678u;
  }

  void setFace(CrabFaceId id, uint32_t nowMs) {
    if (id >= FACE_COUNT) id = FACE_IDLE;
    if (face_ != id) {
      face_ = id;
      faceStartMs_ = nowMs;
    }
  }

  CrabFaceId currentFace() const { return face_; }

  void triggerBlink(uint32_t nowMs, bool isDouble = false) {
    blinkStartMs_ = nowMs;
    blinkActive_ = true;
    doubleBlinkPending_ = isDouble;
  }

  void render(uint32_t nowMs) {
    memset(fb, 0, sizeof(fb));

    const int w = CRAB_EYE_W;
    const int h = CRAB_EYE_H;
    int gap = CRAB_EYE_GAP;
    if (w * 2 + gap > WIDTH - 12) gap = WIDTH - 12 - w * 2;
    const int leftX  = (WIDTH - (w * 2 + gap)) / 2;
    const int rightX = leftX + w + gap;
    const int baseY  = (HEIGHT - h) / 2 + CRAB_EYE_Y_OFFSET;
    const int cx     = WIDTH / 2;
    const uint32_t t = nowMs - faceStartMs_;

    const bool blinkable = (face_ == FACE_IDLE || face_ == FACE_LISTEN || face_ == FACE_SHY ||
                            face_ == FACE_CALM || face_ == FACE_CHECKIN || face_ == FACE_COMFORT ||
                            face_ == FACE_TEARY || face_ == FACE_SWEAT);
    if (blinkable && (int32_t)(nowMs - nextAutoBlinkMs_) >= 0) {
      triggerBlink(nowMs, (face_ == FACE_IDLE) && ((nextRand() % 4) == 0));
      nextAutoBlinkMs_ = nowMs + (face_ == FACE_CALM ? 3800u : 2700u) + (nextRand() % 2000u);
    }
    if (doubleBlinkPending_ && (nowMs - blinkStartMs_ > 250)) {
      doubleBlinkPending_ = false;
      blinkStartMs_ = nowMs;
      blinkActive_ = true;
    }

    if (CRAB_MICRO_LIFE && face_ == FACE_IDLE && (int32_t)(nowMs - nextAutoGlanceMs_) >= 0) {
      uint32_t r = nextRand() % 10;
      glanceDir_ = (r < 3) ? -1 : ((r < 6) ? 1 : 0);
      glanceUntilMs_ = nowMs + 1200 + (nextRand() % 800);
      nextAutoGlanceMs_ = glanceUntilMs_ + 2400 + (nextRand() % 2200);
    }
    const int glanceX = (CRAB_MICRO_LIFE && (int32_t)(glanceUntilMs_ - nowMs) > 0) ? (glanceDir_ * 4) : 0;

    int blinkH = h;
    if (blinkActive_) {
      uint32_t bt = nowMs - blinkStartMs_;
      if (bt >= 180) {
        blinkActive_ = false;
      } else if (bt < 35) {
        blinkH = clampInt((h * 45) / 100, 4, h);
      } else if (bt < 130) {
        blinkH = 2;
      } else {
        blinkH = clampInt((h * 55) / 100, 4, h);
      }
    }

    const int breathY = (CRAB_MICRO_LIFE && (((nowMs / 1200) & 1) != 0)) ? 1 : 0;

    switch (face_) {
      case FACE_IDLE: {
        int y = baseY + (h - blinkH) / 2 + (blinkH == h ? breathY : 0);
        fillRect(leftX + glanceX, y, w, blinkH, true);
        fillRect(rightX + glanceX, y, w, blinkH, true);
        break;
      }
      case FACE_WAKE: {
        uint32_t cyc = t % 1600u;
        int pop = (cyc < 320u) ? 4 : ((cyc < 520u) ? -2 : 0);
        int eh = clampInt(h + pop, 8, 22);
        int y = baseY + (h - eh) / 2 - (cyc < 320u ? 1 : 0);
        if (y < 3) y = 3;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        if (CRAB_SHOW_PROPS) {
          bool p = ((t / 200u) & 1u) == 0u;
          drawSpark(WIDTH - 11, 7, p);
          drawSpark(9, 22, !p);
        }
        break;
      }
      case FACE_LISTEN: {
        int eh = (blinkH == h) ? clampInt(h + 2, 8, 20) : blinkH;
        int y = baseY + (h - eh) / 2 - 1;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        if (CRAB_SHOW_PROPS) {
          static const uint8_t hs[6] = {4, 10, 14, 8, 12, 6};
          uint32_t tk = nowMs / 150;
          int h1 = hs[tk % 6], h2 = hs[(tk + 2) % 6];
          fillRect(6, (HEIGHT - h1) / 2, 2, h1, true);
          fillRect(10, (HEIGHT - h2) / 2, 2, h2, true);
          fillRect(WIDTH - 12, (HEIGHT - h2) / 2, 2, h2, true);
          fillRect(WIDTH - 8, (HEIGHT - h1) / 2, 2, h1, true);
        }
        break;
      }
      case FACE_THINK: {
        int step = (t / 850) % 4;
        int dx = (step < 2) ? -4 : 4;
        int eh = clampInt(h - 2, 8, 22);
        int y = (baseY - 3 < 3) ? 3 : (baseY - 3);
        fillRect(leftX + dx, y, w, eh, true);
        fillRect(rightX + dx, y, w, eh, true);
        if (CRAB_SHOW_PROPS) {
          int active = (nowMs / 300) % 3;
          for (int i = 0; i < 3; ++i) {
            fillRect(cx - 9 + i * 8, (i == active) ? 22 : 24, 4, (i == active) ? 4 : 2, true);
          }
          if (((nowMs / 360) & 1) == 0) drawSpark(WIDTH - 10, 6, false);
        }
        break;
      }
      case FACE_TALK: {
        int beat = (nowMs / 130) % 6;
        int bob = (beat == 1 || beat == 4) ? -1 : 0;
        bool tb = ((nowMs / 2800) % 10 == 0) && ((nowMs % 2800) < 120);
        int eh = tb ? 2 : h;
        int y = baseY + (h - eh) / 2 + bob - 1;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        if (CRAB_SHOW_PROPS) {
          static const uint8_t bars[6][5] = {
            {2, 6, 10, 6, 2}, {4, 8, 4, 8, 4}, {2, 4, 8, 4, 2},
            {6, 10, 6, 10, 6}, {2, 6, 4, 6, 2}, {2, 2, 4, 2, 2}
          };
          for (int i = 0; i < 5; ++i) {
            int bh = bars[beat][i];
            fillRect(cx - 11 + i * 5, 27 - bh, 3, bh, true);
          }
        }
        break;
      }
      case FACE_ERROR: {
        drawCrossEye(leftX, baseY, w, h);
        drawCrossEye(rightX, baseY, w, h);
        if (CRAB_SHOW_PROPS && (((nowMs / 450) & 1) == 0)) fillRect(cx - 7, 25, 14, 2, true);
        break;
      }
      case FACE_HAPPY: {
        int bounce = (((nowMs / 280) & 1) == 0) ? -2 : 1;
        drawHappyEye(leftX, baseY + bounce, w, h);
        drawHappyEye(rightX, baseY + bounce, w, h);
        if (CRAB_SHOW_PROPS) {
          bool alt = ((nowMs / 300) & 1) != 0;
          drawSpark(8, alt ? 8 : 10, alt);
          drawSpark(WIDTH - 10, alt ? 10 : 8, !alt);
        }
        break;
      }
      case FACE_WINK: {
        int bob = (((nowMs / 480) & 1) == 0) ? 0 : -1;
        fillRect(leftX, baseY + bob, w, h, true);
        drawWinkChevron(rightX, baseY + bob, w, h, false);
        if (CRAB_SHOW_PROPS) drawSpark(WIDTH - 10, 8, ((nowMs / 320) & 1) == 0);
        break;
      }
      case FACE_LAUGH: {
        bool open = (((nowMs / 170) & 1) == 0);
        int bounce = open ? -2 : 1;
        drawHappyEye(leftX, baseY - 1 + bounce, w, h);
        drawHappyEye(rightX, baseY - 1 + bounce, w, h);
        if (CRAB_SHOW_PROPS) {
          int my = open ? 18 : 20;
          fillRect(cx - 8, my, 16, 2, true);
          fillRect(cx - 6, my + 2, 12, open ? 4 : 2, true);
          fillRect(cx - 4, my + (open ? 6 : 4), 8, 2, true);
          fillRect(7, open ? 8 : 11, 2, 2, true);
          fillRect(WIDTH - 9, open ? 11 : 8, 2, 2, true);
        }
        break;
      }
      case FACE_LOVE: {
        bool beat = (((nowMs / 320) & 1) == 0);
        int hy = baseY + (h - 16) / 2 + (beat ? -1 : 1);
        if (hy < 2) hy = 2;
        drawHeart16(leftX + (w - 16) / 2, hy);
        drawHeart16(rightX + (w - 16) / 2, hy);
        if (CRAB_SHOW_PROPS && beat) drawHeart7(cx - 3, 21);
        break;
      }
      case FACE_STARRY: {
        bool alt = (((nowMs / 260) & 1) == 0);
        int sy = baseY + (h - 16) / 2;
        if (sy < 2) sy = 2;
        drawStar16(leftX + (w - 16) / 2, sy + (alt ? -1 : 0));
        drawStar16(rightX + (w - 16) / 2, sy + (alt ? 0 : -1));
        if (CRAB_SHOW_PROPS) {
          drawSpark(8, alt ? 7 : 21, false);
          drawSpark(WIDTH - 9, alt ? 21 : 7, false);
        }
        break;
      }
      case FACE_PLAYFUL: {
        int wiggle = (((nowMs / 300) & 1) == 0) ? -1 : 1;
        int eh = clampInt(h - 4, 8, h);
        fillRect(leftX, baseY, w, eh, true);
        drawWinkChevron(rightX, baseY - 1, w, h, false);
        if (CRAB_SHOW_PROPS) {
          fillRect(cx - 7, 19, 14, 2, true);
          fillRect(cx + wiggle, 21, 6, 5, true);
          fillRect(cx + wiggle + 1, 26, 4, 1, true);
          fillRect(cx + wiggle + 2, 21, 2, 3, false);
        }
        break;
      }
      case FACE_CALM: {
        int eh = clampInt(h - 4, 8, h);
        if (blinkH < eh) eh = blinkH;
        int y = baseY + (h - eh) / 2;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        if (CRAB_SHOW_PROPS) {
          fillRect(cx - 14, 24, 28, 2, true);
          int pos = (nowMs / 100) % 24;
          fillRect(cx - 14 + pos, 23, 4, 4, true);
        }
        break;
      }
      case FACE_FOCUS: {
        int eh = clampInt((h * 45) / 100, 6, h);
        int y = baseY + (h - eh) / 2;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        int span = (w - 4 > 2) ? (w - 4) : 2;
        int scan = (nowMs / 140) % span;
        fillRect(leftX + 1 + scan, y + 1, 2, (eh - 2 > 2) ? (eh - 2) : 2, false);
        fillRect(rightX + 1 + scan, y + 1, 2, (eh - 2 > 2) ? (eh - 2) : 2, false);
        if (CRAB_SHOW_PROPS) {
          fillRect(6, 7, 2, 18, true); fillRect(6, 7, 5, 2, true); fillRect(6, 23, 5, 2, true);
          fillRect(WIDTH - 8, 7, 2, 18, true); fillRect(WIDTH - 11, 7, 5, 2, true); fillRect(WIDTH - 11, 23, 5, 2, true);
        }
        break;
      }
      case FACE_SURE: {
        uint32_t cyc = t % 2200u;
        int nod = (cyc > 180u && cyc < 500u) ? 3 : 0;
        int eh = clampInt(h - 2, 10, h);
        int y = baseY + (h - eh) / 2 + nod;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        if (CRAB_SHOW_PROPS) drawCheck10(cx - 5, 13);
        break;
      }
      case FACE_SERIOUS: {
        int eh = clampInt(h - 4, 10, h);
        int y = baseY + 3;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        fillRect(leftX - 1, y - 4, w + 2, 2, true);
        fillRect(rightX - 1, y - 4, w + 2, 2, true);
        if (CRAB_SHOW_PROPS && (((nowMs / 520) & 1) == 0)) drawBang(cx - 1, 12);
        break;
      }
      case FACE_CURIOUS: {
        int lh = clampInt(h + 2, 8, 20);
        int rh = clampInt(h - 6, 8, 20);
        fillRect(leftX, baseY + (h - lh) / 2 + 1, w, lh, true);
        fillRect(rightX, (baseY - 2 < 4) ? 4 : (baseY - 2), w, rh, true);
        if (CRAB_SHOW_PROPS) {
          int qy = (((nowMs / 380) & 1) == 0) ? 4 : 6;
          drawQMark(WIDTH - 12, qy);
        }
        break;
      }
      case FACE_CHECKIN: {
        int eh = (blinkH == h) ? clampInt(h + 1, 8, 20) : blinkH;
        int y = baseY + (h - eh) / 2;
        fillRect(leftX + 2, y, w, eh, true);
        fillRect(rightX - 2, y, w, eh, true);
        if (CRAB_SHOW_PROPS) {
          int by = (((nowMs / 450) & 1) == 0) ? 11 : 13;
          drawBubble12(cx - 6, by);
          if (((nowMs / 500) & 1) == 0) drawSpark(WIDTH - 9, 7, false);
        }
        break;
      }
      case FACE_SURPRISE: {
        int eh = clampInt(h + 6, 12, 22);
        int y = baseY + (h - eh) / 2;
        if (y < 4) y = 4;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        if ((t % 1800u) < 1100u && w >= 10 && eh >= 12) {
          fillRect(leftX + 3, y + 4, w - 6, eh - 8, false);
          fillRect(rightX + 3, y + 4, w - 6, eh - 8, false);
        }
        if (CRAB_SHOW_PROPS) {
          int by = (((nowMs / 260) & 1) == 0) ? 5 : 7;
          drawBang(WIDTH - 10, by);
          drawBang(8, by);
        }
        break;
      }
      case FACE_SHY: {
        int eh = (blinkH == h) ? clampInt(h - 4, 8, 20) : blinkH;
        int y = baseY + (h - eh) / 2 + 2;
        fillRect(leftX + 2, y, w, eh, true);
        fillRect(rightX - 2, y, w, eh, true);
        if (CRAB_SHOW_PROPS) {
          int by = baseY + h + 1;
          if (by > HEIGHT - 6) by = HEIGHT - 6;
          for (int k = 0; k < 3; ++k) {
            fillRect(leftX - 3 + k * 4, by, 2, 2, true);
            fillRect(leftX - 4 + k * 4, by + 2, 2, 2, true);
            fillRect(rightX + w - 7 + k * 4, by, 2, 2, true);
            fillRect(rightX + w - 8 + k * 4, by + 2, 2, 2, true);
          }
        }
        break;
      }
      case FACE_ANGRY: {
        int shake = (((nowMs / 130) & 1) == 0) ? -1 : 1;
        int aw = w + 2;
        int y = baseY;
        fillRect(leftX - 1 + shake, y, aw, h, true);
        fillRect(rightX - 1 + shake, y, aw, h, true);
        int cut = clampInt(h / 3, 4, 7);
        for (int r = 0; r < cut; ++r) {
          int cutW = ((cut - r) * aw) / (cut + 1);
          fillRect(leftX - 1 + shake + aw - cutW, y + r, cutW, 1, false);
          fillRect(rightX - 1 + shake, y + r, cutW, 1, false);
        }
        break;
      }
      case FACE_COMFORT: {
        int eh = clampInt(h - 2, 10, h);
        if (blinkH < eh) eh = blinkH;
        int y = baseY + (h - eh) / 2 + 1;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        for (int r = 0; r < 4; ++r) {
          int cw = 4 - r;
          fillRect(leftX, y + r, cw, 1, false);
          fillRect(rightX + w - cw, y + r, cw, 1, false);
        }
        if (CRAB_SHOW_PROPS) {
          int hy = (((nowMs / 520) & 1) == 0) ? 14 : 16;
          drawHeart7(cx - 3, hy);
        }
        break;
      }
      case FACE_SLEEP: {
        int eh = (t < 280u) ? clampInt((h * 45) / 100, 4, 16) : ((t < 560u) ? 4 : 2);
        int breathe = (((nowMs / 1100) & 1) == 0) ? 0 : 1;
        int y = baseY + (h - eh) / 2 + 3 + breathe;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        if (CRAB_SHOW_PROPS) {
          int zp = (nowMs / 480) % 4;
          if (zp >= 1) drawZSmall(WIDTH - 18, 15 - zp);
          if (zp >= 2) drawZBig(WIDTH - 11, 7 - (zp - 2));
        }
        break;
      }
      case FACE_PARTY: {
        int bounce = (((nowMs / 200) & 1) == 0) ? -2 : 1;
        drawHappyEye(leftX, baseY + bounce, w, h);
        drawHappyEye(rightX, baseY + bounce, w, h);
        if (CRAB_SHOW_PROPS) {
          int ph = (nowMs / 220) % 3;
          static const int8_t pts[3][6][2] = {
            {{6,6},{13,22},{-4,6},{6,23},{-10,7},{-15,21}},
            {{9,14},{5,23},{3,8},{-8,22},{-7,15},{-12,5}},
            {{7,8},{14,12},{-2,23},{8,6},{-9,22},{-14,11}}
          };
          for (int i = 0; i < 6; ++i) {
            int px = pts[ph][i][0];
            if (i == 2 || i == 3) px = cx + px;
            else if (i >= 4) px = WIDTH + px;
            fillRect(px, pts[ph][i][1], (i % 2 == 0) ? 3 : 2, 2, true);
          }
          drawSpark(cx, (ph == 1) ? 13 : 15, false);
        }
        break;
      }
      // ===== 新增 6 套 (24..29) =====
      case FACE_TEARY: {
        int quiver = (((nowMs / 180) & 1) == 0) ? 0 : 1;
        int eh = clampInt(h - 2, 10, h);
        if (blinkH < eh) eh = blinkH;
        int y = baseY + (h - eh) / 2;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        for (int r = 0; r < 5; ++r) {
          int cw = 5 - r;
          fillRect(leftX, y + r, cw, 1, false);
          fillRect(rightX + w - cw, y + r, cw, 1, false);
        }
        if (eh >= 10) {
          fillRect(leftX + 3, y + eh - 5 + (quiver ? 0 : -1), 3, 2, false);
          fillRect(rightX + w - 6, y + eh - 5 + (quiver ? 0 : -1), 3, 2, false);
        }
        if (CRAB_SHOW_PROPS) {
          int yL = y + eh + (int)((nowMs / 260) % 6);
          int yR = y + eh + (int)(((nowMs + 780) / 260) % 6);
          if (yL <= HEIGHT - 5) drawDrop3(leftX + 2, yL);
          if (yR <= HEIGHT - 5) drawDrop3(rightX + w - 5, yR);
          fillRect(cx - 5, 23 + quiver, 4, 2, true);
          fillRect(cx - 1, 22 + quiver, 2, 2, true);
          fillRect(cx + 1, 23 + quiver, 4, 2, true);
        }
        break;
      }
      case FACE_CRY: {
        int shake = (((nowMs / 110) & 1) == 0) ? -1 : 1;
        drawWinkChevron(leftX + shake, baseY - 2, w, h - 2, true);
        drawWinkChevron(rightX + shake, baseY - 2, w, h - 2, false);
        if (CRAB_SHOW_PROPS) {
          int phase = (nowMs / 120) % 4;
          for (int row = 17; row <= 27; row += 2) {
            if (((row + phase) % 4) < 3) {
              fillRect(leftX + 3, row, 3, 2, true);
              fillRect(leftX + 8, row, 2, 2, true);
              fillRect(rightX + 4, row, 2, 2, true);
              fillRect(rightX + 8, row, 3, 2, true);
            }
          }
          fillRect(cx - 5, 20, 10, 6, true);
          fillRect(cx - 3, 22, 6, 3, false);
        }
        break;
      }
      case FACE_SWEAT: {
        int eh = clampInt(h - 2, 10, h);
        if (blinkH < eh) eh = blinkH;
        int y = baseY + (h - eh) / 2;
        fillRect(leftX + 2, y, w, eh, true);
        fillRect(rightX + 2, y, w, eh, true);
        if (eh >= 10) {
          fillRect(leftX + 2, y, 4, 3, false);
          fillRect(rightX + 2, y, 4, 3, false);
        }
        if (CRAB_SHOW_PROPS) {
          int dy = (nowMs / 320) % 8;
          drawSweat6(WIDTH - 14, 4 + dy);
          fillRect(cx - 8, 24, 3, 2, true);
          fillRect(cx - 2, 24, 3, 2, true);
          fillRect(cx + 4, 24, 3, 2, true);
        }
        break;
      }
      case FACE_DIZZY: {
        bool alt = (((nowMs / 180) & 1) == 0);
        int sy = baseY + (h - 16) / 2;
        if (sy < 2) sy = 2;
        int lx = leftX + (w - 16) / 2;
        int rx = rightX + (w - 16) / 2;
        drawSwirl16(lx, sy + (alt ? 0 : 1), alt);
        drawSwirl16(rx, sy + (alt ? 1 : 0), !alt);
        if (CRAB_SHOW_PROPS) {
          int wave = alt ? 0 : 1;
          for (int i = 0; i < 6; ++i) {
            fillRect(cx - 11 + i * 4, 24 + ((i + wave) % 2), 3, 2, true);
          }
        }
        break;
      }
      case FACE_CODING: {
        int eh = clampInt(h - 6, 8, h);
        int scanX = (int)((nowMs / 260) % 3) - 1;
        int y = (baseY - 2 < 4) ? 4 : (baseY - 2);
        fillRect(leftX + scanX * 2, y, w, eh, true);
        fillRect(rightX + scanX * 2, y, w, eh, true);
        if (CRAB_SHOW_PROPS) {
          int tap = (nowMs / 130) % 2;
          fillRect(cx - 14, 24, 28, 3, true);
          fillRect(cx - 12, 25, 4, 1, false);
          fillRect(cx - 5, 25, 4, 1, false);
          fillRect(cx + 2, 25, 4, 1, false);
          fillRect(cx + 9, 25, 3, 1, false);
          fillRect(cx - 10, tap == 0 ? 19 : 21, 5, 3, true);
          fillRect(cx + 5,  tap == 0 ? 21 : 19, 5, 3, true);
          int ln = (nowMs / 220) % 3;
          fillRect(6, 7 + ln * 5, 8, 2, true);
          fillRect(6, 10 + ln * 5, 5, 2, true);
          fillRect(WIDTH - 14, 17 - ln * 4, 8, 2, true);
        }
        break;
      }
      case FACE_COFFEE: {
        int eh = 6;
        int bob = (((nowMs / 900) & 1) == 0) ? 0 : 1;
        int y = baseY + 4 + bob;
        fillRect(leftX, y, w, eh, true);
        fillRect(rightX, y, w, eh, true);
        fillRect(leftX + 2, y + eh - 2, w - 4, 2, false);
        fillRect(rightX + 2, y + eh - 2, w - 4, 2, false);
        if (CRAB_SHOW_PROPS) {
          drawCup13(cx - 6, 19);
          int st = (nowMs / 360) % 2;
          fillRect(cx - 4 + st, 12, 2, 2, true);
          fillRect(cx - 3 - st, 15, 2, 2, true);
          fillRect(cx + 1 - st, 11, 2, 2, true);
          fillRect(cx + 2 + st, 14, 2, 2, true);
        }
        break;
      }
      default: break;
    }

    if (CRAB_DEBUG_BORDER) {
      fillRect(0, 0, WIDTH, 1, true);
      fillRect(0, HEIGHT - 1, WIDTH, 1, true);
      fillRect(0, 0, 1, HEIGHT, true);
      fillRect(WIDTH - 1, 0, 1, HEIGHT, true);
    }
  }

  template <typename CmdFn, typename DataFn>
  void flushToSSD1309(CmdFn sendCmd, DataFn sendData) const {
    for (int page = 0; page < PAGES; ++page) {
      sendCmd(static_cast<uint8_t>(0xB0 + page));
      sendCmd(0x00);
      sendCmd(0x10);
      const uint8_t* row = &fb[page * WIDTH];
      for (int x = 0; x < WIDTH; ++x) sendData(row[x]);
    }
  }

private:
  CrabFaceId face_ = FACE_IDLE;
  uint32_t faceStartMs_ = 0;
  uint32_t blinkStartMs_ = 0;
  bool blinkActive_ = false;
  bool doubleBlinkPending_ = false;
  uint32_t nextAutoBlinkMs_ = 0;
  int8_t glanceDir_ = 0;
  uint32_t glanceUntilMs_ = 0;
  uint32_t nextAutoGlanceMs_ = 0;
  uint32_t rng_ = 0x12345678u;

  uint32_t nextRand() {
    rng_ ^= rng_ << 13; rng_ ^= rng_ >> 17; rng_ ^= rng_ << 5;
    return rng_;
  }
  static int clampInt(int v, int lo, int hi) { return v < lo ? lo : (v > hi ? hi : v); }

  void setPx(int x, int y, bool on) {
    if (x < 0 || x >= WIDTH || y < 0 || y >= HEIGHT) return;
    int idx = (y >> 3) * WIDTH + x;
    uint8_t mask = static_cast<uint8_t>(1u << (y & 7));
    if (on) fb[idx] |= mask;
    else fb[idx] &= static_cast<uint8_t>(~mask);
  }
  void fillRect(int x, int y, int w, int h, bool on) {
    for (int dy = 0; dy < h; ++dy) for (int dx = 0; dx < w; ++dx) setPx(x + dx, y + dy, on);
  }
  void drawBits16(int x, int y, const uint16_t* rows, int nRows, int widthBits) {
    for (int r = 0; r < nRows; ++r) {
      uint16_t row = rows[r];
      for (int c = 0; c < widthBits; ++c) {
        if ((row >> (widthBits - 1 - c)) & 1u) setPx(x + c, y + r, true);
      }
    }
  }

  void drawHappyEye(int x, int y, int w, int h) {
    int thick = (h >= 20) ? 6 : 5;
    int topY = y + (h - (thick + 4)) / 2;
    int t1 = (w * 3) / 10;
    int t2 = (w * 6) / 10;
    for (int i = 0; i < w; ++i) {
      int d2 = 2 * i - (w - 1);
      if (d2 < 0) d2 = -d2;
      int dy = (d2 <= t1) ? 0 : ((d2 <= t2) ? 2 : 4);
      fillRect(x + i, topY + dy, 1, thick, true);
    }
  }
  void drawWinkChevron(int x, int y, int w, int h, bool flipRight) {
    int cy = y + h / 2;
    int span = (w < 12) ? w : 12;
    int ox = x + (w - span) / 2;
    int steps = span / 2;
    for (int i = 0; i <= steps; ++i) {
      int dy = (i * 5) / (steps > 0 ? steps : 1);
      int px = flipRight ? (ox + span - 2 - i * 2) : (ox + i * 2);
      fillRect(px, cy - dy - 1, 2, 2, true);
      fillRect(px, cy + dy - 1, 2, 2, true);
    }
  }
  void drawCrossEye(int x, int y, int w, int h) {
    int size = (w < h) ? w : h;
    int ox = x + (w - size) / 2;
    int oy = y + (h - size) / 2;
    const int t = (size >= 16) ? 4 : ((size >= 8) ? 3 : 2);
    for (int i = 0; i <= size - t; ++i) {
      fillRect(ox + i, oy + i, t, t, true);
      fillRect(ox + (size - t - i), oy + i, t, t, true);
    }
  }
  void drawSpark(int cx, int cy, bool big) {
    int r = big ? 3 : 2;
    fillRect(cx - r, cy, r * 2 + 1, 1, true);
    fillRect(cx, cy - r, 1, r * 2 + 1, true);
    fillRect(cx - 1, cy - 1, 3, 3, true);
  }
  void drawHeart16(int x, int y) {
    static const uint16_t rows[16] = {
      0x3C3C, 0x7E7E, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, 0x7FFE,
      0x7FFE, 0x3FFC, 0x1FF8, 0x0FF0, 0x07E0, 0x03C0, 0x0180, 0x0180
    };
    drawBits16(x, y, rows, 16, 16);
  }
  void drawHeart7(int x, int y) {
    static const uint16_t rows[6] = { 0x36, 0x7F, 0x7F, 0x3E, 0x1C, 0x08 };
    drawBits16(x, y, rows, 6, 7);
  }
  void drawStar16(int x, int y) {
    static const uint16_t rows[16] = {
      0x0180, 0x0180, 0x03C0, 0x03C0, 0x07E0, 0x0FF0, 0x3FFC, 0xFFFF,
      0xFFFF, 0x3FFC, 0x0FF0, 0x07E0, 0x03C0, 0x03C0, 0x0180, 0x0180
    };
    drawBits16(x, y, rows, 16, 16);
  }
  void drawCheck10(int x, int y) {
    static const uint16_t rows[7] = { 0x003, 0x007, 0x00E, 0x31C, 0x3B8, 0x1F0, 0x0E0 };
    drawBits16(x, y, rows, 7, 10);
  }
  void drawBubble12(int x, int y) {
    static const uint16_t rows[7] = { 0x7FE, 0xFFF, 0xCCF, 0xFFF, 0x7FE, 0x180, 0x300 };
    drawBits16(x, y, rows, 7, 12);
  }
  void drawDrop3(int x, int y) {
    static const uint16_t rows[4] = { 0x2, 0x7, 0x7, 0x2 };
    drawBits16(x, y, rows, 4, 3);
  }
  void drawSweat6(int x, int y) {
    static const uint16_t rows[6] = { 0x0C, 0x0C, 0x1E, 0x3F, 0x33, 0x1E };
    drawBits16(x, y, rows, 6, 6);
  }
  void drawCup13(int x, int y) {
    static const uint16_t rows[7] = { 0x1FF8, 0x1FFB, 0x1819, 0x1819, 0x1FFB, 0x0FF0, 0x07E0 };
    drawBits16(x, y, rows, 7, 13);
  }
  void drawSwirl16(int x, int y, bool phaseA) {
    static const uint16_t rowsA[16] = {
      0x3FFC, 0x7FFE, 0xC003, 0xC003, 0xCFF3, 0xCFF3, 0xCC33, 0xCDB3,
      0xCDB3, 0xCC03, 0xCFF3, 0xCFF3, 0xC003, 0xC003, 0x7FF8, 0x3FF0
    };
    static const uint16_t rowsB[16] = {
      0x0FFC, 0x1FFE, 0xC003, 0xC003, 0xCFF3, 0xCFF3, 0xC033, 0xCDB3,
      0xCDB3, 0xCC33, 0xCFF3, 0xCFF3, 0xC003, 0xC003, 0x7FFE, 0x3FFC
    };
    drawBits16(x, y, phaseA ? rowsA : rowsB, 16, 16);
  }
  void drawQMark(int x, int y) {
    fillRect(x + 1, y, 4, 1, true); fillRect(x, y + 1, 2, 1, true);
    fillRect(x + 4, y + 1, 2, 2, true); fillRect(x + 2, y + 3, 3, 1, true);
    fillRect(x + 2, y + 4, 2, 1, true); fillRect(x + 2, y + 6, 2, 2, true);
  }
  void drawBang(int x, int y) { fillRect(x, y, 2, 5, true); fillRect(x, y + 6, 2, 2, true); }
  void drawZSmall(int x, int y) {
    fillRect(x, y, 4, 1, true); setPx(x + 2, y + 1, true);
    setPx(x + 1, y + 2, true); fillRect(x, y + 3, 4, 1, true);
  }
  void drawZBig(int x, int y) {
    fillRect(x, y, 6, 1, true); fillRect(x + 4, y + 1, 2, 1, true);
    fillRect(x + 3, y + 2, 2, 1, true); fillRect(x + 2, y + 3, 2, 1, true);
    fillRect(x + 1, y + 4, 2, 1, true); fillRect(x, y + 5, 6, 1, true);
  }
};
