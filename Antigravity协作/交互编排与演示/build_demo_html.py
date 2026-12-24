# -*- coding: utf-8 -*-
"""
小螃蟹 · 3D 全链路交互演示台离线 HTML 生成器
将以下 4 份真实定版资产打包为单个双击即开、零外网依赖、支持 3D 模型热替换的 HTML 文件：
  1. models/little_crab_v5.3_webmesh.json     (真实 Blender 外观网格，后续可 1 键热替换)
  2. 小螃蟹_全链路交互编排总表_v1.0.json       (几何无关交互契约)
  3. 表情系统 v3.1 30 套像素渲染内核           (16x22 / gap=62 / 无白框)
  4. 音效系统 v1.1 16 套 16kHz 同源 PCM 引擎   (0.78 tri + 0.24 sq / +1半音 / 1.05x)
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MESH_JSON = os.path.join(BASE_DIR, "models", "little_crab_v5.3_webmesh.json")
ORCH_JSON = os.path.join(BASE_DIR, "小螃蟹_全链路交互编排总表_v1.0.json")
OUT_HTML = os.path.join(BASE_DIR, "小螃蟹_3D全链路交互演示台.html")

with open(MESH_JSON, "r", encoding="utf-8") as f:
    mesh_data = json.load(f)

with open(ORCH_JSON, "r", encoding="utf-8") as f:
    orch_data = json.load(f)

mesh_str = json.dumps(mesh_data, ensure_ascii=False, separators=(",", ":"))
orch_str = json.dumps(orch_data, ensure_ascii=False, separators=(",", ":"))

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>小螃蟹 · 3D 全链路交互演示台 v1.0（外观 × 表情 × 音效 × 人设）</title>
<style>
  :root {
    --bg: #f4f1ea;
    --surface: #ffffff;
    --surface-2: #faf8f4;
    --border: #e5dfd5;
    --border-strong: #d3cabe;
    --text: #1f2329;
    --muted: #6c727f;
    --crab: #f26b21;
    --crab-dark: #d85712;
    --crab-soft: rgba(242, 107, 33, 0.12);
    --calm: #2563eb;
    --calm-soft: rgba(37, 99, 235, 0.10);
    --safe: #15803d;
    --safe-soft: rgba(21, 128, 61, 0.11);
    --danger: #dc2626;
    --danger-soft: rgba(220, 38, 38, 0.12);
    --warn: #b45309;
    --warn-soft: rgba(180, 83, 9, 0.12);
    --shadow: 0 8px 28px rgba(34, 28, 20, 0.07);
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    line-height: 1.45;
  }

  /* Header */
  header {
    position: sticky;
    top: 0;
    z-index: 30;
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
    padding: 12px 20px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .brand {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .brand h1 {
    margin: 0;
    font-size: 17px;
    font-weight: 800;
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    letter-spacing: -0.01em;
  }
  .brand .sub {
    font-size: 11.5px;
    color: var(--muted);
  }
  .pill {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 999px;
    background: var(--crab-soft);
    color: var(--crab-dark);
    border: 1px solid rgba(242, 107, 33, 0.28);
  }
  .pill.blue { background: var(--calm-soft); color: var(--calm); border-color: rgba(37, 99, 235, 0.25); }
  .pill.green { background: var(--safe-soft); color: var(--safe); border-color: rgba(21, 128, 61, 0.25); }
  .pill.red { background: var(--danger-soft); color: var(--danger); border-color: rgba(220, 38, 38, 0.30); }
  .pill.gray { background: #f0ece4; color: #535966; border-color: var(--border); }

  .hdr-actions {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }

  button {
    font-family: inherit;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--text);
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: 9px;
    padding: 7px 12px;
    cursor: pointer;
    transition: all 0.15s ease;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 5px;
  }
  button:hover {
    border-color: #b7ab9c;
    background: var(--surface-2);
    transform: translateY(-0.5px);
  }
  button:active { transform: translateY(0); }
  button.primary {
    background: var(--crab);
    border-color: var(--crab);
    color: #fff;
  }
  button.primary:hover { background: var(--crab-dark); border-color: var(--crab-dark); }
  button.active {
    background: var(--crab-soft);
    border-color: var(--crab);
    color: var(--crab-dark);
  }
  button.calm-active {
    background: var(--calm-soft);
    border-color: var(--calm);
    color: var(--calm);
  }
  button.danger {
    background: var(--danger);
    border-color: var(--danger);
    color: #fff;
    font-weight: 700;
    box-shadow: 0 3px 10px rgba(220, 38, 38, 0.25);
  }
  button.danger:hover { filter: brightness(1.06); background: #b91c1c; }
  button.danger.latched {
    animation: pulseStop 1.1s infinite;
    background: #991b1b;
  }
  @keyframes pulseStop {
    0%, 100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.45); }
    50% { box-shadow: 0 0 0 7px rgba(220, 38, 38, 0); }
  }
  button.sm { padding: 5px 9px; font-size: 11.5px; border-radius: 7px; }

  /* Main layout */
  .layout {
    max-width: 1480px;
    margin: 0 auto;
    padding: 16px 20px 28px;
    display: grid;
    grid-template-columns: minmax(0, 1.32fr) 450px;
    gap: 16px;
    align-items: start;
  }
  @media (max-width: 1120px) {
    .layout { grid-template-columns: 1fr; }
  }
  .col { display: flex; flex-direction: column; gap: 14px; }

  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    box-shadow: var(--shadow);
    padding: 14px 16px;
  }
  .card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 10px;
    flex-wrap: wrap;
  }
  .card-head h2 {
    margin: 0;
    font-size: 14px;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 7px;
  }

  /* 3D Stage */
  .stage-card {
    padding: 0;
    overflow: hidden;
    position: relative;
  }
  .viewport-wrap {
    position: relative;
    width: 100%;
    height: 520px;
    background: radial-gradient(circle at 50% 42%, #ffffff 0%, #f4f0e8 60%, #e7e1d6 100%);
    user-select: none;
    touch-action: none;
  }
  @media (max-width: 1120px) {
    .viewport-wrap { height: 420px; }
  }
  canvas#glCanvas {
    width: 100%;
    height: 100%;
    display: block;
    cursor: grab;
  }
  canvas#glCanvas:active { cursor: grabbing; }

  .drop-overlay {
    position: absolute;
    inset: 12px;
    border: 2.5px dashed var(--crab);
    border-radius: 14px;
    background: rgba(255, 248, 243, 0.92);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
    z-index: 20;
    pointer-events: none;
    color: var(--crab-dark);
    font-weight: 700;
    font-size: 15px;
  }
  .viewport-wrap.dragover .drop-overlay { display: flex; }

  .stage-top-left {
    position: absolute;
    top: 12px;
    left: 12px;
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    z-index: 10;
    pointer-events: none;
  }
  .stage-chip {
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(211, 202, 190, 0.85);
    border-radius: 999px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 600;
    color: var(--text);
    display: inline-flex;
    align-items: center;
    gap: 5px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  }
  .stage-top-right {
    position: absolute;
    top: 12px;
    right: 12px;
    display: flex;
    gap: 5px;
    flex-wrap: wrap;
    z-index: 10;
  }
  .stage-top-right button {
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(8px);
    padding: 5px 9px;
    font-size: 11px;
    border-radius: 8px;
  }
  .stage-top-right button.active {
    background: var(--crab);
    color: #fff;
    border-color: var(--crab);
  }

  .speech-bar {
    position: absolute;
    left: 14px;
    right: 14px;
    bottom: 14px;
    background: rgba(255, 255, 255, 0.93);
    backdrop-filter: blur(10px);
    border: 1px solid var(--border-strong);
    border-radius: 13px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    box-shadow: 0 6px 20px rgba(34, 28, 20, 0.08);
    z-index: 10;
  }
  .speech-bar.p0-alert {
    border-color: var(--danger);
    background: rgba(254, 242, 242, 0.96);
  }
  .speech-main {
    display: flex;
    flex-direction: column;
    gap: 3px;
    min-width: 0;
  }
  .speech-line {
    font-size: 13.5px;
    font-weight: 700;
    color: var(--text);
  }
  .speech-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    align-items: center;
    font-size: 11px;
    color: var(--muted);
    font-family: ui-monospace, Consolas, monospace;
  }
  .stage-footnote {
    padding: 8px 14px;
    background: var(--surface-2);
    border-top: 1px solid var(--border);
    font-size: 11.5px;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }

  /* Mode & Backoff Panel */
  .mode-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-bottom: 11px;
  }
  @media (max-width: 640px) { .mode-grid { grid-template-columns: 1fr; } }
  .mode-btn {
    flex-direction: column;
    align-items: flex-start;
    padding: 9px 11px;
    text-align: left;
    gap: 2px;
  }
  .mode-btn .m-title { font-size: 12.5px; font-weight: 700; }
  .mode-btn .m-desc { font-size: 11px; font-weight: 400; color: var(--muted); }
  .mode-btn.active .m-desc { color: #9a4515; }
  .mode-btn.calm-active .m-desc { color: #1d4ed8; }

  .backoff-box {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 11px 12px;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }
  .backoff-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .switch-label {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    user-select: none;
  }
  .switch-label input { accent-color: var(--crab); width: 15px; height: 15px; }
  .countdown-wrap {
    display: none;
    flex-direction: column;
    gap: 6px;
    padding: 9px 11px;
    background: #fff7ed;
    border: 1px solid #fdba74;
    border-radius: 10px;
  }
  .countdown-wrap.active { display: flex; }
  .progress-track {
    width: 100%;
    height: 7px;
    background: #fed7aa;
    border-radius: 999px;
    overflow: hidden;
  }
  .progress-fill {
    height: 100%;
    width: 100%;
    background: var(--crab);
    transition: width 0.1s linear;
  }
  .backoff-stats {
    font-size: 11.5px;
    color: var(--muted);
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    font-family: ui-monospace, Consolas, monospace;
  }

  /* Right Panel: OLED Monitor */
  .oled-monitor {
    background: #101318;
    border-radius: 13px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
    border: 1px solid #252b36;
  }
  .oled-bezel {
    background: #040507;
    padding: 8px 10px;
    border-radius: 9px;
    border: 2px solid #272d38;
    box-shadow: inset 0 0 10px rgba(0, 0, 0, 0.85);
    width: 100%;
    display: flex;
    justify-content: center;
  }
  canvas#oledMirror {
    width: 100%;
    max-width: 384px;
    height: auto;
    aspect-ratio: 4 / 1;
    image-rendering: pixelated;
    display: block;
    background: #000;
  }
  .oled-toolbar {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    flex-wrap: wrap;
  }
  .oled-toolbar button {
    background: #1d222c;
    border-color: #323949;
    color: #edf1f7;
    padding: 5px 9px;
    font-size: 11.5px;
  }
  .oled-toolbar button:hover { background: #28303e; border-color: #4b556b; }
  .oled-toolbar button.primary { background: var(--crab); border-color: var(--crab); color: #fff; }
  .telemetry-grid {
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 6px;
    margin-top: 8px;
  }
  .tele-item {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 6px 8px;
    display: flex;
    flex-direction: column;
    gap: 1px;
  }
  .tele-item .k { font-size: 10.5px; color: var(--muted); }
  .tele-item .v { font-size: 11.5px; font-weight: 700; font-family: ui-monospace, Consolas, monospace; color: var(--text); word-break: break-all; }

  /* Tabs & Grids */
  .main-tabs {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 5px;
    margin-bottom: 10px;
  }
  .main-tabs button {
    padding: 7px 6px;
    font-size: 12px;
    border-radius: 9px;
  }
  .sub-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 10px;
  }
  .sub-tabs button {
    padding: 4px 9px;
    font-size: 11px;
    border-radius: 999px;
  }
  .scroll-list {
    max-height: 440px;
    overflow-y: auto;
    padding-right: 3px;
  }
  .scn-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 7px;
  }
  .scn-card {
    width: 100%;
    text-align: left;
    flex-direction: column;
    align-items: stretch;
    padding: 9px 11px;
    gap: 4px;
    background: var(--surface-2);
  }
  .scn-card:hover { background: #fff; }
  .scn-card.active {
    background: #fff7f2;
    border-color: var(--crab);
  }
  .scn-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
  }
  .scn-title { font-size: 12.5px; font-weight: 700; color: var(--text); }
  .scn-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    font-size: 10.5px;
    font-family: ui-monospace, Consolas, monospace;
    color: var(--muted);
  }
  .scn-line { font-size: 11.5px; font-weight: 400; color: #525866; }

  .mini-grid-2 {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 6px;
  }
  .mini-btn {
    text-align: left;
    flex-direction: column;
    align-items: flex-start;
    padding: 7px 9px;
    gap: 2px;
    background: var(--surface-2);
  }
  .mini-btn .n { font-size: 12px; font-weight: 700; }
  .mini-btn .t { font-size: 10.5px; font-weight: 400; color: var(--muted); font-family: ui-monospace, Consolas, monospace; }

  /* Chat tab */
  .chat-log {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px;
    height: 220px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 7px;
    margin-bottom: 8px;
  }
  .chat-msg {
    font-size: 12px;
    padding: 7px 10px;
    border-radius: 10px;
    max-width: 92%;
  }
  .chat-msg.user { align-self: flex-end; background: #262b34; color: #fff; }
  .chat-msg.crab { align-self: flex-start; background: #fff; border: 1px solid var(--border); color: var(--text); }
  .chat-msg .m { display: block; font-size: 10px; color: var(--crab-dark); font-family: ui-monospace, Consolas, monospace; margin-bottom: 2px; }
  .chat-input-row { display: flex; gap: 6px; margin-bottom: 8px; }
  .chat-input-row input {
    flex: 1;
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 12.5px;
    font-family: inherit;
    outline: none;
  }
  .chat-input-row input:focus { border-color: var(--crab); }
  .quick-chips { display: flex; flex-wrap: wrap; gap: 5px; }
  .quick-chips button { padding: 4px 8px; font-size: 11px; }

  .vol-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 9px;
    font-size: 12px;
    color: var(--muted);
  }
  .vol-row input[type="range"] { flex: 1; accent-color: var(--crab); }

  .hidden { display: none !important; }
  .webgl-fallback {
    position: absolute;
    inset: 0;
    display: none;
    align-items: center;
    justify-content: center;
    padding: 24px;
    text-align: center;
    color: var(--muted);
    font-size: 13px;
  }
</style>
</head>
<body>

<header>
  <div class="brand">
    <h1>
      🦀 小螃蟹 · 3D 全链路交互演示台
      <span class="pill" id="hdrModelBadge">模型：v5.3 默认</span>
      <span class="pill blue">表情 v3.1 (30套)</span>
      <span class="pill green">音效 v1.1 (16套同源PCM)</span>
    </h1>
    <div class="sub">纯离线双击可玩 · 交互契约与外壳几何解耦 · 后续哒哒定版机械模型后点右侧「热替换 3D 模型」3 秒无缝换壳，零返工</div>
  </div>
  <div class="hdr-actions">
    <input type="file" id="meshFileInput" accept=".json" class="hidden" />
    <button onclick="document.getElementById('meshFileInput').click()" title="导入由 export_demo_mesh.py 从新 .blend 导出的 webmesh.json">🔄 热替换 3D 模型 (.json)</button>
    <button id="btnResetMesh" class="hidden" onclick="resetDefaultMesh()">↩ 恢复 v5.3</button>
    <button onclick="runVoiceFlowDemo()">▶ 完整语音流演练</button>
    <button id="btnStopP0" class="danger" onclick="toggleStopP0()">🛑 急停 STOP (P0)</button>
  </div>
</header>

<div class="layout">
  <!-- LEFT: 3D STAGE + MODE & BACKOFF SANDBOX -->
  <div class="col">
    <section class="card stage-card">
      <div class="viewport-wrap" id="viewportWrap">
        <canvas id="glCanvas"></canvas>
        <div class="webgl-fallback" id="webglFallback">当前浏览器未开启 WebGL，但右侧 128×32 OLED 表情、16 套同源音效与人设退避逻辑仍可正常体验。</div>
        <div class="drop-overlay">📦 松开鼠标即可热替换小螃蟹 3D 外观模型 (.json)</div>

        <div class="stage-top-left">
          <span class="stage-chip" id="chipMeshInfo">v5.3 · 10,580 三角面</span>
          <span class="stage-chip" id="chipMotion">动作意图：ACT_WAVE_RIGHT</span>
        </div>

        <div class="stage-top-right">
          <button id="camHero" class="active" onclick="setCameraPreset('hero')">3/4 主视</button>
          <button id="camFront" onclick="setCameraPreset('front')">正视看屏</button>
          <button id="camLeft" onclick="setCameraPreset('left')">左侧视</button>
          <button id="camTop" onclick="setCameraPreset('top')">俯视</button>
          <button id="btnTurntable" onclick="toggleTurntable()">⟳ 自动慢转</button>
        </div>

        <div class="speech-bar" id="speechBar">
          <div class="speech-main">
            <div class="speech-line" id="speechLine">小螃蟹上线啦，鲨鱼今天冲哪个项目？</div>
            <div class="speech-meta" id="speechMeta">P1_HARDWARE · FACE_WAKE · SFX_BOOT · ACT_WAVE_RIGHT</div>
          </div>
          <button class="sm primary" onclick="replayCurrentScenario()">🔊 再演示</button>
        </div>
      </div>
      <div class="stage-footnote">
        <span>🖱️ 左键拖拽 360° 旋转 · 滚轮缩放 · 空格眨眼 · 拖入新 <code>*_webmesh.json</code> 可实时换壳</span>
        <span>注：本页为离线交互与产品体验原型，动作仅为语义示意；真实舵机角度与安全放行以迈迈/哒哒/提提实测为准</span>
      </div>
    </section>

    <section class="card">
      <div class="card-head">
        <h2>🧠 人设模式切换 &amp; 智能防打扰退避沙盒（v1.1 定版规则）</h2>
        <span class="pill gray" id="modeStatusPill">当前：默认·伴工模式</span>
      </div>

      <div class="mode-grid">
        <button class="mode-btn active" id="mode_companion" onclick="setPresenceMode('companion')">
          <span class="m-title">🦀 默认 · 伴工模式</span>
          <span class="m-desc">90分钟轻敲门，不催睡、可退避</span>
        </button>
        <button class="mode-btn" id="mode_focus_dnd" onclick="setPresenceMode('focus_dnd')">
          <span class="m-title">🎧 心流 · 勿扰模式</span>
          <span class="m-desc">0 主动打扰，静音专注陪跑</span>
        </button>
        <button class="mode-btn" id="mode_care_chat" onclick="setPresenceMode('care_chat')">
          <span class="m-title">💬 求贴贴 · 陪聊模式</span>
          <span class="m-desc">仅你点名开启，偏温暖情绪价值</span>
        </button>
      </div>

      <div class="backoff-box">
        <div class="backoff-row">
          <label class="switch-label">
            <input type="checkbox" id="chkQuietHours" onchange="onQuietToggle()" />
            🌙 模拟深夜静默窗（23:30–08:30，严禁主动出声与催睡，仅手动唤醒回应）
          </label>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button class="sm primary" onclick="triggerProactiveCheckin()">🚪 模拟主动轻敲门</button>
            <button class="sm" onclick="resetBackoffState()">↺ 重置退避计数</button>
          </div>
        </div>

        <div class="countdown-wrap" id="countdownWrap">
          <div class="backoff-row">
            <strong style="font-size:12.5px; color:#9a3412;" id="countdownLabel">轻敲门等待回应中：剩余 10.0 秒…</strong>
            <div style="display:flex; gap:6px;">
              <button class="sm primary" onclick="respondToCheckin()">👋 鲨鱼回应它</button>
              <button class="sm" onclick="fastForwardMiss()">⏩ 快进 10 秒超时（测退避）</button>
            </div>
          </div>
          <div class="progress-track"><div class="progress-fill" id="countdownFill"></div></div>
        </div>

        <div class="backoff-stats" id="backoffStats">
          连续未回应：0 / 2 · 下次轻敲间隔：90 min · 主动权：允许（伴工模式）· 催睡规则：已永久关闭
        </div>
      </div>
    </section>
  </div>

  <!-- RIGHT: OLED MIRROR + TABS -->
  <div class="col">
    <section class="card">
      <div class="card-head">
        <h2>📺 2.23&quot; OLED 实屏同步镜（128×32 · v3.1 无白框）</h2>
        <span class="pill" id="faceIdBadge">FACE_WAKE (#1)</span>
      </div>

      <div class="oled-monitor">
        <div class="oled-bezel">
          <canvas id="oledMirror" width="384" height="96"></canvas>
        </div>
        <div class="oled-toolbar">
          <div style="display:flex; gap:5px;">
            <button onclick="triggerBlink(false)">😉 眨眼</button>
            <button onclick="triggerBlink(true)">😉×2 连眨</button>
            <button id="btnMute" onclick="toggleMute()">🔊 音效开</button>
          </div>
          <button class="primary" onclick="replayCurrentSfx()">▶ 重播音效</button>
        </div>
      </div>

      <div class="telemetry-grid">
        <div class="tele-item"><span class="k">优先级 Priority</span><span class="v" id="telePriority">P1_HARDWARE</span></div>
        <div class="tele-item"><span class="k">表情枚举 Face</span><span class="v" id="teleFace">FACE_WAKE (1)</span></div>
        <div class="tele-item"><span class="k">音效枚举 SFX</span><span class="v" id="teleSfx">SFX_BOOT (0)</span></div>
        <div class="tele-item"><span class="k">语义动作 Motion</span><span class="v" id="teleMotion">ACT_WAVE_RIGHT</span></div>
      </div>
    </section>

    <section class="card">
      <div class="main-tabs">
        <button id="tab_scn" class="active" onclick="switchTab('scn')">🎭 20 场景</button>
        <button id="tab_face" onclick="switchTab('face')">👀 30 表情</button>
        <button id="tab_sfx" onclick="switchTab('sfx')">🔊 16 音效</button>
        <button id="tab_chat" onclick="switchTab('chat')">💬 模拟对话</button>
      </div>

      <!-- TAB 1: 20 SCENARIOS -->
      <div id="pane_scn">
        <div class="sub-tabs" id="scnCatTabs"></div>
        <div class="scroll-list">
          <div class="scn-grid" id="scnGrid"></div>
        </div>
      </div>

      <!-- TAB 2: 30 FACES -->
      <div id="pane_face" class="hidden">
        <div class="sub-tabs" id="faceCatTabs"></div>
        <div class="scroll-list">
          <div class="mini-grid-2" id="faceGrid"></div>
        </div>
      </div>

      <!-- TAB 3: 16 SFX -->
      <div id="pane_sfx" class="hidden">
        <div class="vol-row">
          <span>试听音量</span>
          <input type="range" id="rngVol" min="10" max="90" step="5" value="55" oninput="onVolChange(this.value)" />
          <strong id="valVol" style="color:var(--text); min-width:34px;">55%</strong>
          <button class="sm" onclick="downloadCurrentWav()">⬇ 导出 WAV</button>
        </div>
        <div class="scroll-list">
          <div class="mini-grid-2" id="sfxGrid"></div>
        </div>
      </div>

      <!-- TAB 4: CHAT SIM -->
      <div id="pane_chat" class="hidden">
        <div class="chat-log" id="chatLog"></div>
        <div class="chat-input-row">
          <input type="text" id="chatInput" placeholder="输入对话测试联动，如：帮我冷静分析电路 / 3D打印成功啦 / 急停..." />
          <button class="primary" onclick="sendChat()">发送</button>
        </div>
        <div class="quick-chips">
          <button onclick="quickChat('小螃蟹帮我冷静分析一下这个电源接线')">理性分析</button>
          <button onclick="quickChat('3D打印一次通过啦！太爽了')">庆祝里程碑</button>
          <button onclick="quickChat('我现在进入心流勿扰，别吵我')">切换勿扰</button>
          <button onclick="quickChat('陪我敲代码写方案吧')">搬砖陪跑</button>
          <button onclick="quickChat('呜呜好委屈，方案又卡住了')">求安慰/委屈</button>
          <button onclick="quickChat('哎呀接错线了好尴尬')">汗颜尴尬</button>
          <button onclick="quickChat('急停！别动！')">触发 P0 急停</button>
        </div>
      </div>
    </section>
  </div>
</div>

<script>
// ==================== 1. EMBEDDED ASSETS (OFFLINE ZERO-CDN) ====================
const DEFAULT_CRAB_MESH = __EMBEDDED_MESH_JSON__;
const CRAB_ORCHESTRATION = __EMBEDDED_ORCH_JSON__;

// ==================== 2. AUTHENTIC v3.1 30-FACE RENDERER (16x22, gap=62, NO BORDER) ====================
const OLED_W = 128, OLED_H = 32;
const FACES = [
  { idx: 0,  id: 'FACE_IDLE',     cat: 'voice',  cn: '待机 · 自然眨眼',   tag: '0 · 呼吸/偷看' },
  { idx: 1,  id: 'FACE_WAKE',     cat: 'voice',  cn: '唤醒 · 我在呢！',   tag: '1 · 弹跳 + ✦' },
  { idx: 2,  id: 'FACE_LISTEN',   cat: 'voice',  cn: '聆听 · 认真听',     tag: '2 · 像素声波' },
  { idx: 3,  id: 'FACE_THINK',    cat: 'voice',  cn: '思考 · Clawd动脑',  tag: '3 · 斜视 + 点' },
  { idx: 4,  id: 'FACE_TALK',     cat: 'voice',  cn: '说话 · 活泼播报',   tag: '4 · 5段语音条' },
  { idx: 5,  id: 'FACE_ERROR',    cat: 'voice',  cn: '断网 · 迷糊晕晕',   tag: '5 · 8-bit × ×' },
  { idx: 6,  id: 'FACE_HAPPY',    cat: 'lively', cn: '开心 · 像素笑眼',   tag: '6 · 阶梯 ^ ^' },
  { idx: 7,  id: 'FACE_WINK',     cat: 'lively', cn: '放电 · 俏皮Wink',   tag: '7 · 方眼 + >' },
  { idx: 8,  id: 'FACE_LAUGH',    cat: 'lively', cn: '大笑 · 乐疯啦',     tag: '8 · 笑眼蹦跳' },
  { idx: 9,  id: 'FACE_LOVE',     cat: 'lively', cn: '超喜欢 · 爱心眼',   tag: '9 · 跳动 ♥ ♥' },
  { idx: 10, id: 'FACE_STARRY',   cat: 'lively', cn: '星星眼 · 崇拜你',   tag: '10 · 四角星 ✦' },
  { idx: 11, id: 'FACE_PLAYFUL',  cat: 'lively', cn: '搞怪 · 吐舌嘻嘻',   tag: '11 · 俏皮吐舌' },
  { idx: 12, id: 'FACE_CALM',     cat: 'calm',   cn: '冷静 · 理性分析',   tag: '12 · 平静扫描线' },
  { idx: 13, id: 'FACE_FOCUS',    cat: 'calm',   cn: '专注 · 核查模式',   tag: '13 · 窄眼扫描' },
  { idx: 14, id: 'FACE_SURE',     cat: 'calm',   cn: '确认 · 收到没问题', tag: '14 · 点头 + ✓' },
  { idx: 15, id: 'FACE_SERIOUS',  cat: 'calm',   cn: '认真 · 冷静提醒',   tag: '15 · 粗眉 + !' },
  { idx: 16, id: 'FACE_CURIOUS',  cat: 'calm',   cn: '疑惑 · 挑眉琢磨',   tag: '16 · 大小眼 + ?' },
  { idx: 17, id: 'FACE_CHECKIN',  cat: 'calm',   cn: '主动关心 · 轻敲门', tag: '17 · 靠拢 + 气泡' },
  { idx: 18, id: 'FACE_SURPRISE', cat: 'mood',   cn: '惊讶 · 瞪大眼',     tag: '18 · 空心瞪眼' },
  { idx: 19, id: 'FACE_SHY',      cat: 'mood',   cn: '害羞 · 被夸啦',     tag: '19 · 微垂 + ///' },
  { idx: 20, id: 'FACE_ANGRY',    cat: 'mood',   cn: '傲娇 · 鼓脸生气',   tag: '20 · 45° 怒眉' },
  { idx: 21, id: 'FACE_COMFORT',  cat: 'mood',   cn: '安慰 · 摸摸头',     tag: '21 · 柔和 + ♥' },
  { idx: 22, id: 'FACE_SLEEP',    cat: 'mood',   cn: '困倦 · 打盹休眠',   tag: '22 · 扁平 + zZ' },
  { idx: 23, id: 'FACE_PARTY',    cat: 'mood',   cn: '庆祝 · 里程碑烟花', tag: '23 · 笑眼烟花' },
  { idx: 24, id: 'FACE_TEARY',    cat: 'new',    cn: '委屈 · 眼泪汪汪',   tag: '24 · 含泪滑落' },
  { idx: 25, id: 'FACE_CRY',      cat: 'new',    cn: '爆哭 · 瀑布眼泪',   tag: '25 · > < 泪瀑' },
  { idx: 26, id: 'FACE_SWEAT',    cat: 'new',    cn: '汗颜 · 尴尬冷汗',   tag: '26 · 右瞟大汗' },
  { idx: 27, id: 'FACE_DIZZY',    cat: 'new',    cn: '晕乎乎 · 脑子转圈', tag: '27 · 旋转漩涡' },
  { idx: 28, id: 'FACE_CODING',   cat: 'new',    cn: '搬砖 · Clawd敲代码',tag: '28 · 扫屏键盘' },
  { idx: 29, id: 'FACE_COFFEE',   cat: 'new',    cn: '摸鱼 · 喝咖啡充电', tag: '29 · 半眯热杯' },
];
const FACE_BY_ID = Object.fromEntries(FACES.map(f => [f.id, f]));

const fb = new Uint8Array(OLED_W * OLED_H);
function clearFB() { fb.fill(0); }
function setPx(x, y, on = 1) {
  x = Math.round(x); y = Math.round(y);
  if (x < 0 || x >= OLED_W || y < 0 || y >= OLED_H) return;
  fb[y * OLED_W + x] = on ? 1 : 0;
}
function fillRect(x, y, w, h, on = 1) {
  const x0 = Math.round(x), y0 = Math.round(y), w0 = Math.round(w), h0 = Math.round(h);
  for (let dy = 0; dy < h0; dy++) for (let dx = 0; dx < w0; dx++) setPx(x0 + dx, y0 + dy, on);
}
function drawBitmap(x, y, rows) {
  for (let r = 0; r < rows.length; r++) {
    const line = rows[r];
    for (let c = 0; c < line.length; c++) if (line[c] === '#') setPx(x + c, y + r, 1);
  }
}

const BMP_SPARK_BIG  = ['...#...','...#...','..###..','#######','..###..','...#...','...#...'];
const BMP_SPARK_SM   = ['..#..','.###.','#####','.###.','..#..'];
const BMP_QMARK      = ['.####.','##..##','....##','..###.','..##..','......','..##..','..##..'];
const BMP_BANG       = ['##','##','##','##','##','..','##','##'];
const BMP_Z_SM       = ['####','..#.','.#..','####'];
const BMP_Z_BIG      = ['######','....##','...##.','..##..','.##...','######'];
const BMP_HEART_EYE  = [
  '..####....####..','.######..######.','################','################',
  '################','################','################','.##############.',
  '.##############.','..############..','...##########...','....########....',
  '.....######.....','......####......','.......##.......','.......##.......',
];
const BMP_HEART_SM   = ['.##.##.','#######','#######','.#####.','..###..','...#...'];
const BMP_STAR_EYE   = [
  '.......##.......','.......##.......','......####......','......####......',
  '.....######.....','....########....','..############..','################',
  '################','..############..','....########....','.....######.....',
  '......####......','......####......','.......##.......','.......##.......',
];
const BMP_CHECK      = ['........##','.......###','......###.','##...###..','###.###...','.#####....','..###.....'];
const BMP_BUBBLE     = ['.##########.','############','##..##..####','############','.##########.','...##.......','..##........'];
const BMP_DROP_SM    = ['.#.','###','###','.#.'];
const BMP_SWEAT_DROP = ['..##..','..##..','.####.','######','##..##','.####.'];
const BMP_CUP        = ['##########...','##########.##','##......##..#','##......##..#','##########.##','.########....','..######.....'];
const BMP_SWIRL_A    = [
  '..############..','.##############.','##............##','##............##',
  '##..########..##','##..########..##','##..##....##..##','##..##.##.##..##',
  '##..##.##.##..##','##..##........##','##..########..##','##..########..##',
  '##............##','##............##','.############...','..##########....',
];
const BMP_SWIRL_B    = [
  '....##########..','...############.','##............##','##............##',
  '##..########..##','##..########..##','##........##..##','##..##.##.##..##',
  '##..##.##.##..##','##..##....##..##','##..########..##','##..########..##',
  '##............##','##............##','.##############.','..############..',
];

function drawHappyEye(x, y, w, h) {
  const thick = h >= 20 ? 6 : 5;
  const topY = y + Math.floor((h - (thick + 4)) / 2);
  const t1 = Math.floor((w * 3) / 10);
  const t2 = Math.floor((w * 6) / 10);
  for (let i = 0; i < w; i++) {
    const d2 = Math.abs(2 * i - (w - 1));
    const dy = d2 <= t1 ? 0 : (d2 <= t2 ? 2 : 4);
    fillRect(x + i, topY + dy, 1, thick, 1);
  }
}
function drawWinkChevron(x, y, w, h, flipRight = false) {
  const cy = y + Math.floor(h / 2);
  const span = Math.min(w, 12);
  const ox = x + Math.floor((w - span) / 2);
  const steps = Math.floor(span / 2);
  for (let i = 0; i <= steps; i++) {
    const dy = Math.round((i * 5) / Math.max(1, steps));
    const px = flipRight ? (ox + span - 2 - i * 2) : (ox + i * 2);
    fillRect(px, cy - dy - 1, 2, 2, 1);
    fillRect(px, cy + dy - 1, 2, 2, 1);
  }
}
function drawCrossEye(x, y, w, h) {
  const size = Math.min(w, h);
  const ox = x + Math.floor((w - size) / 2);
  const oy = y + Math.floor((h - size) / 2);
  const t = size >= 16 ? 4 : (size >= 8 ? 3 : 2);
  for (let i = 0; i <= size - t; i++) {
    fillRect(ox + i, oy + i, t, t, 1);
    fillRect(ox + (size - t - i), oy + i, t, t, 1);
  }
}

// ==================== 3. AUTHENTIC v1.1 16-SFX同源 PCM SYNTH ====================
const SFX_LIST = [
  { idx: 0,  id: 'SFX_BOOT',     face: 'FACE_WAKE',     cn: '开机 · 元气启动',   notes: [[523,90,0.8],[659,90,0.85],[784,90,0.9],[1047,180,1.0]] },
  { idx: 1,  id: 'SFX_WAKE',     face: 'FACE_WAKE',     cn: '唤醒 · 叮咚我在！', notes: [[784,75,0.85],[0,20,0],[1047,140,1.0]] },
  { idx: 2,  id: 'SFX_LISTEN',   face: 'FACE_LISTEN',   cn: '聆听 · 开始收音',   notes: [[659,60,0.7],[880,95,0.85]] },
  { idx: 3,  id: 'SFX_THINK',    face: 'FACE_THINK',    cn: '思考 · Clawd 嘀嗒', notes: [[587,55,0.55],[0,65,0],[740,55,0.55],[0,65,0],[880,70,0.6]] },
  { idx: 4,  id: 'SFX_ERROR',    face: 'FACE_ERROR',    cn: '断网 · 故障提示',   notes: [[392,130,0.85],[0,35,0],[294,220,0.9]] },
  { idx: 5,  id: 'SFX_HAPPY',    face: 'FACE_HAPPY',    cn: '开心 · 雀跃跳音',   notes: [[523,65,0.8],[659,65,0.85],[784,65,0.9],[1047,110,1.0],[0,25,0],[784,70,0.8],[1047,140,0.95]] },
  { idx: 6,  id: 'SFX_WINK',     face: 'FACE_WINK',     cn: '放电 · 俏皮 Wink',  notes: [[880,60,0.8],[1175,115,0.95]] },
  { idx: 7,  id: 'SFX_LAUGH',    face: 'FACE_LAUGH',    cn: '大笑 · 乐疯啦',     notes: [[784,55,0.85],[988,55,0.9],[0,25,0],[880,55,0.85],[1047,55,0.95],[0,25,0],[988,55,0.85],[1319,110,1.0]] },
  { idx: 8,  id: 'SFX_LOVE',     face: 'FACE_LOVE',     cn: '喜欢 · 甜暖心动',   notes: [[659,95,0.75],[831,95,0.85],[988,95,0.9],[1319,200,0.95]] },
  { idx: 9,  id: 'SFX_PARTY',    face: 'FACE_PARTY',    cn: '庆祝 · 里程碑烟花', notes: [[523,80,0.85],[659,80,0.9],[784,80,0.95],[1047,150,1.0],[0,40,0],[784,80,0.9],[1047,260,1.0]] },
  { idx: 10, id: 'SFX_CALM',     face: 'FACE_CALM',     cn: '冷静 · 切入理性态', notes: [[440,95,0.7],[0,30,0],[587,130,0.75]] },
  { idx: 11, id: 'SFX_SURE',     face: 'FACE_SURE',     cn: '确认 · 收到没问题', notes: [[698,65,0.8],[0,20,0],[932,120,0.9]] },
  { idx: 12, id: 'SFX_SERIOUS',  face: 'FACE_SERIOUS',  cn: '认真 · 冷静提醒',   notes: [[587,90,0.8],[0,60,0],[587,110,0.85]] },
  { idx: 13, id: 'SFX_CHECKIN',  face: 'FACE_CHECKIN',  cn: '主动关心 · 轻敲门', notes: [[587,80,0.65],[0,30,0],[740,80,0.7],[0,30,0],[880,140,0.75]] },
  { idx: 14, id: 'SFX_TEARY',    face: 'FACE_TEARY',    cn: '委屈 · 眼泪汪汪',   notes: [[740,100,0.75],[659,100,0.7],[587,120,0.65],[494,210,0.6]] },
  { idx: 15, id: 'SFX_SURPRISE', face: 'FACE_SURPRISE', cn: '惊讶 · 哇塞瞪眼',   notes: [[523,50,0.8],[784,50,0.9],[1319,130,1.0]] },
];
const SFX_BY_ID = Object.fromEntries(SFX_LIST.map(s => [s.id, s]));

const SFX_SAMPLE_RATE = 16000;
const SFX_BASE_PEAK   = 0.45;
const SFX_HYBRID_TRI  = 0.78;
const SFX_HYBRID_SQ   = 0.24;
const SFX_EXP_DECAY_K = 9.21034037;
const SFX_PITCH_SEMI  = 1;
const SFX_TEMPO       = 1.05;

let audioCtx = null;
let activeSource = null;

function ensureAudio() {
  if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  if (audioCtx.state === 'suspended') audioCtx.resume();
}
function stopAudio() {
  if (activeSource) {
    try { activeSource.stop(); } catch (_) {}
    activeSource = null;
  }
}
function renderSfxPcm(sfx, gainScale) {
  const sr = SFX_SAMPLE_RATE;
  let totalSamples = 0;
  const segs = sfx.notes.map(([hz, ms, vel]) => {
    const n = Math.max(1, Math.round((ms / 1000 / SFX_TEMPO) * sr));
    totalSamples += n;
    const f = hz <= 0 ? 0 : hz * Math.pow(2, SFX_PITCH_SEMI / 12);
    return { f, n, vel };
  });
  const pcm = new Int16Array(totalSamples);
  let pos = 0;
  for (const seg of segs) {
    const atk = Math.max(1, Math.min(Math.round(sr * 0.008), Math.floor(seg.n / 5)));
    const rel = Math.max(1, Math.min(Math.round(sr * 0.025), Math.floor(seg.n * 0.35)));
    for (let i = 0; i < seg.n; i++) {
      let s = 0;
      if (seg.f > 0) {
        const ph = (i * seg.f / sr) % 1;
        const tri = 4 * Math.abs(ph - 0.5) - 1;
        const sq = ph < 0.5 ? 1 : -1;
        const raw = tri * SFX_HYBRID_TRI + sq * SFX_HYBRID_SQ;
        let env = 1;
        if (i < atk) env = i / atk;
        else if (i >= seg.n - rel) env = Math.exp(-SFX_EXP_DECAY_K * ((i - (seg.n - rel)) / rel));
        s = raw * env * seg.vel * gainScale * SFX_BASE_PEAK;
      }
      pcm[pos++] = Math.max(-32767, Math.min(32767, Math.round(s * 32767)));
    }
  }
  return { pcm, sampleRate: sr };
}
function playSfxById(sfxId) {
  if (!sfxId || app.muted || app.stopLatched) return;
  const sfx = SFX_BY_ID[sfxId];
  if (!sfx) return;
  try {
    ensureAudio();
    stopAudio();
    const { pcm, sampleRate } = renderSfxPcm(sfx, app.volume);
    const buf = audioCtx.createBuffer(1, pcm.length, sampleRate);
    const ch = buf.getChannelData(0);
    for (let i = 0; i < pcm.length; i++) ch[i] = pcm[i] / 32767;
    const src = audioCtx.createBufferSource();
    src.buffer = buf;
    src.connect(audioCtx.destination);
    src.start();
    activeSource = src;
  } catch (_) {}
}

// ==================== 4. APP STATE ====================
const app = {
  // v3.1 locked OLED geometry
  eyeW: 16, eyeH: 22, eyeGap: 62,
  face: 'FACE_WAKE',
  sfx: 'SFX_BOOT',
  motion: 'ACT_WAVE_RIGHT',
  priority: 'P1_HARDWARE',
  line: '小螃蟹上线啦，鲨鱼今天冲哪个项目？',
  activeScenarioId: 'SCN_01_BOOT',

  // Mode & Backoff (v1.1 persona)
  mode: 'companion',
  quietHours: false,
  missCount: 0,
  nextIntervalMin: 90,
  silentAfterMisses: false,
  checkinDeadlineMs: 0,

  // Stop P0 & Audio
  stopLatched: false,
  muted: false,
  volume: 0.55,

  // Face micro-life timers
  faceStartMs: performance.now(),
  motionStartMs: performance.now(),
  blinkStartMs: -9999,
  blinkDoublePending: false,
  nextAutoBlinkMs: performance.now() + 2600,
  glanceDir: 0,
  glanceUntilMs: 0,
  nextAutoGlanceMs: performance.now() + 3400,

  // UI tabs & filters
  tab: 'scn',
  scnCat: 'all',
  faceCat: 'all',
  flowTimers: [],
};

function clearFlowTimers() {
  app.flowTimers.forEach(t => clearTimeout(t));
  app.flowTimers = [];
}

function triggerBlink(isDouble = false) {
  app.blinkStartMs = performance.now();
  app.blinkDoublePending = isDouble;
}

function renderOledFrame(now) {
  clearFB();
  const w = app.eyeW, h = app.eyeH;
  const total = w * 2 + app.eyeGap;
  const leftX = Math.floor((OLED_W - total) / 2);
  const rightX = leftX + w + app.eyeGap;
  const baseY = Math.floor((OLED_H - h) / 2);
  const t = now - app.faceStartMs;
  const cx = Math.floor(OLED_W / 2);

  const blinkable = ['FACE_IDLE','FACE_LISTEN','FACE_SHY','FACE_CALM','FACE_CHECKIN','FACE_COMFORT','FACE_TEARY','FACE_SWEAT'];
  if (blinkable.includes(app.face) && now >= app.nextAutoBlinkMs) {
    triggerBlink(app.face === 'FACE_IDLE' && Math.random() < 0.24);
    app.nextAutoBlinkMs = now + (app.face === 'FACE_CALM' ? 3800 : 2700) + Math.random() * 2000;
  }
  if (app.blinkDoublePending && now - app.blinkStartMs > 250) {
    app.blinkDoublePending = false;
    app.blinkStartMs = now;
  }
  if (app.face === 'FACE_IDLE' && now >= app.nextAutoGlanceMs) {
    const r = Math.random();
    app.glanceDir = r < 0.35 ? -1 : (r < 0.7 ? 1 : 0);
    app.glanceUntilMs = now + 1200 + Math.random() * 800;
    app.nextAutoGlanceMs = app.glanceUntilMs + 2400 + Math.random() * 2200;
  }
  const glanceOffset = (now < app.glanceUntilMs) ? app.glanceDir * 4 : 0;

  const bt = now - app.blinkStartMs;
  let blinkH = h;
  if (bt >= 0 && bt < 180) {
    if (bt < 35) blinkH = Math.max(4, Math.floor(h * 0.45));
    else if (bt < 130) blinkH = 2;
    else blinkH = Math.max(4, Math.floor(h * 0.55));
  }
  const breathY = ((Math.floor(now / 1200) % 2) === 1) ? 1 : 0;

  switch (app.face) {
    case 'FACE_IDLE': {
      const y = baseY + Math.floor((h - blinkH) / 2) + (blinkH === h ? breathY : 0);
      fillRect(leftX + glanceOffset, y, w, blinkH, 1);
      fillRect(rightX + glanceOffset, y, w, blinkH, 1);
      break;
    }
    case 'FACE_WAKE': {
      const cycle = t % 1600;
      const pop = cycle < 320 ? 4 : (cycle < 520 ? -2 : 0);
      const eh = Math.min(22, Math.max(8, h + pop));
      const y = Math.max(3, baseY + Math.floor((h - eh) / 2) - (cycle < 320 ? 1 : 0));
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      const p = Math.floor(t / 200) % 2;
      drawBitmap(OLED_W - 14, 4, p === 0 ? BMP_SPARK_BIG : BMP_SPARK_SM);
      drawBitmap(7, 20, p === 0 ? BMP_SPARK_SM : BMP_SPARK_BIG);
      break;
    }
    case 'FACE_LISTEN': {
      const eh = Math.min(20, blinkH === h ? h + 2 : blinkH);
      const y = baseY + Math.floor((h - eh) / 2) - 1;
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      const tick = Math.floor(now / 150);
      const hs = [4, 10, 14, 8, 12, 6];
      const h1 = hs[tick % 6], h2 = hs[(tick + 2) % 6];
      fillRect(6, Math.floor((OLED_H - h1) / 2), 2, h1, 1);
      fillRect(10, Math.floor((OLED_H - h2) / 2), 2, h2, 1);
      fillRect(OLED_W - 12, Math.floor((OLED_H - h2) / 2), 2, h2, 1);
      fillRect(OLED_W - 8, Math.floor((OLED_H - h1) / 2), 2, h1, 1);
      break;
    }
    case 'FACE_THINK': {
      const step = Math.floor(t / 850) % 4;
      const dx = step < 2 ? -4 : 4;
      const eh = Math.max(8, h - 2);
      const y = Math.max(3, baseY - 3);
      fillRect(leftX + dx, y, w, eh, 1); fillRect(rightX + dx, y, w, eh, 1);
      const dot = Math.floor(now / 300) % 3;
      for (let i = 0; i < 3; i++) fillRect(cx - 9 + i * 8, i === dot ? 22 : 24, 4, i === dot ? 4 : 2, 1);
      if (Math.floor(now / 360) % 2 === 0) drawBitmap(OLED_W - 12, 4, BMP_SPARK_SM);
      break;
    }
    case 'FACE_TALK': {
      const beat = Math.floor(now / 130) % 6;
      const bob = (beat === 1 || beat === 4) ? -1 : 0;
      const tb = (Math.floor(now / 2800) % 10 === 0) && ((now % 2800) < 120);
      const eh = tb ? 2 : h;
      const y = baseY + Math.floor((h - eh) / 2) + bob - 1;
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      const bars = [[2,6,10,6,2],[4,8,4,8,4],[2,4,8,4,2],[6,10,6,10,6],[2,6,4,6,2],[2,2,4,2,2]][beat];
      for (let i = 0; i < 5; i++) fillRect(cx - 11 + i * 5, 27 - bars[i], 3, bars[i], 1);
      break;
    }
    case 'FACE_ERROR': {
      drawCrossEye(leftX, baseY, w, h); drawCrossEye(rightX, baseY, w, h);
      if (Math.floor(now / 450) % 2 === 0) fillRect(cx - 7, 25, 14, 2, 1);
      break;
    }
    case 'FACE_HAPPY': {
      const bounce = (Math.floor(now / 280) % 2 === 0) ? -2 : 1;
      drawHappyEye(leftX, baseY + bounce, w, h); drawHappyEye(rightX, baseY + bounce, w, h);
      const alt = Math.floor(now / 300) % 2;
      drawBitmap(5, alt ? 5 : 8, alt ? BMP_SPARK_BIG : BMP_SPARK_SM);
      drawBitmap(OLED_W - 13, alt ? 8 : 5, alt ? BMP_SPARK_SM : BMP_SPARK_BIG);
      break;
    }
    case 'FACE_WINK': {
      const bob = (Math.floor(now / 480) % 2 === 0) ? 0 : -1;
      fillRect(leftX, baseY + bob, w, h, 1);
      drawWinkChevron(rightX, baseY + bob, w, h, false);
      drawBitmap(OLED_W - 13, 5, (Math.floor(now / 320) % 2) === 0 ? BMP_SPARK_BIG : BMP_SPARK_SM);
      break;
    }
    case 'FACE_LAUGH': {
      const open = (Math.floor(now / 170) % 2 === 0);
      const bounce = open ? -2 : 1;
      drawHappyEye(leftX, baseY - 1 + bounce, w, h); drawHappyEye(rightX, baseY - 1 + bounce, w, h);
      const my = open ? 18 : 20;
      fillRect(cx - 8, my, 16, 2, 1);
      fillRect(cx - 6, my + 2, 12, open ? 4 : 2, 1);
      fillRect(cx - 4, my + (open ? 6 : 4), 8, 2, 1);
      fillRect(7, open ? 8 : 11, 2, 2, 1); fillRect(OLED_W - 9, open ? 11 : 8, 2, 2, 1);
      break;
    }
    case 'FACE_LOVE': {
      const beat = (Math.floor(now / 320) % 2 === 0);
      const hy = Math.max(2, baseY + Math.floor((h - 16) / 2) + (beat ? -1 : 1));
      drawBitmap(leftX + Math.floor((w - 16) / 2), hy, BMP_HEART_EYE);
      drawBitmap(rightX + Math.floor((w - 16) / 2), hy, BMP_HEART_EYE);
      if (beat) drawBitmap(cx - 3, 21, BMP_HEART_SM);
      break;
    }
    case 'FACE_STARRY': {
      const alt = (Math.floor(now / 260) % 2 === 0);
      const sy = Math.max(2, baseY + Math.floor((h - 16) / 2));
      drawBitmap(leftX + Math.floor((w - 16) / 2), sy + (alt ? -1 : 0), BMP_STAR_EYE);
      drawBitmap(rightX + Math.floor((w - 16) / 2), sy + (alt ? 0 : -1), BMP_STAR_EYE);
      drawBitmap(6, alt ? 5 : 19, BMP_SPARK_SM);
      drawBitmap(OLED_W - 11, alt ? 19 : 5, BMP_SPARK_SM);
      break;
    }
    case 'FACE_PLAYFUL': {
      const wiggle = (Math.floor(now / 300) % 2 === 0) ? -1 : 1;
      fillRect(leftX, baseY, w, Math.max(8, h - 4), 1);
      drawWinkChevron(rightX, baseY - 1, w, h, false);
      fillRect(cx - 7, 19, 14, 2, 1);
      fillRect(cx + wiggle, 21, 6, 5, 1);
      fillRect(cx + wiggle + 1, 26, 4, 1, 1);
      fillRect(cx + wiggle + 2, 21, 2, 3, 0);
      break;
    }
    case 'FACE_CALM': {
      const eh = Math.min(blinkH, Math.max(8, h - 4));
      const y = baseY + Math.floor((h - eh) / 2);
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      fillRect(cx - 14, 24, 28, 2, 1);
      fillRect(cx - 14 + Math.floor((now / 100) % 24), 23, 4, 4, 1);
      break;
    }
    case 'FACE_FOCUS': {
      const eh = Math.max(6, Math.floor(h * 0.45));
      const y = baseY + Math.floor((h - eh) / 2);
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      const scan = Math.floor((now / 140) % Math.max(2, w - 4));
      fillRect(leftX + 1 + scan, y + 1, 2, Math.max(2, eh - 2), 0);
      fillRect(rightX + 1 + scan, y + 1, 2, Math.max(2, eh - 2), 0);
      fillRect(6, 7, 2, 18, 1); fillRect(6, 7, 5, 2, 1); fillRect(6, 23, 5, 2, 1);
      fillRect(OLED_W - 8, 7, 2, 18, 1); fillRect(OLED_W - 11, 7, 5, 2, 1); fillRect(OLED_W - 11, 23, 5, 2, 1);
      break;
    }
    case 'FACE_SURE': {
      const cycle = t % 2200;
      const nod = (cycle > 180 && cycle < 500) ? 3 : 0;
      const eh = Math.max(10, h - 2);
      const y = baseY + Math.floor((h - eh) / 2) + nod;
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      drawBitmap(cx - 5, 13, BMP_CHECK);
      break;
    }
    case 'FACE_SERIOUS': {
      const eh = Math.max(10, h - 4);
      const y = baseY + 3;
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      fillRect(leftX - 1, y - 4, w + 2, 2, 1); fillRect(rightX - 1, y - 4, w + 2, 2, 1);
      if (Math.floor(now / 520) % 2 === 0) drawBitmap(cx - 1, 12, BMP_BANG);
      break;
    }
    case 'FACE_CURIOUS': {
      const lh = Math.min(20, h + 2), rh = Math.max(8, h - 6);
      fillRect(leftX, baseY + Math.floor((h - lh) / 2) + 1, w, lh, 1);
      fillRect(rightX, Math.max(4, baseY - 2), w, rh, 1);
      drawBitmap(OLED_W - 12, (Math.floor(now / 380) % 2 === 0) ? 4 : 6, BMP_QMARK);
      break;
    }
    case 'FACE_CHECKIN': {
      const eh = Math.min(20, blinkH === h ? h + 1 : blinkH);
      const y = baseY + Math.floor((h - eh) / 2);
      fillRect(leftX + 2, y, w, eh, 1); fillRect(rightX - 2, y, w, eh, 1);
      drawBitmap(cx - 6, (Math.floor(now / 450) % 2 === 0) ? 11 : 13, BMP_BUBBLE);
      if (Math.floor(now / 500) % 2 === 0) drawBitmap(OLED_W - 11, 5, BMP_SPARK_SM);
      break;
    }
    case 'FACE_SURPRISE': {
      const eh = Math.min(22, h + 6);
      const y = Math.max(4, baseY + Math.floor((h - eh) / 2));
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      if ((t % 1800) < 1100) {
        fillRect(leftX + 3, y + 4, w - 6, eh - 8, 0);
        fillRect(rightX + 3, y + 4, w - 6, eh - 8, 0);
      }
      const by = (Math.floor(now / 260) % 2 === 0) ? 5 : 7;
      drawBitmap(OLED_W - 10, by, BMP_BANG); drawBitmap(8, by, BMP_BANG);
      break;
    }
    case 'FACE_SHY': {
      const eh = Math.max(2, blinkH === h ? Math.max(8, h - 4) : blinkH);
      const y = baseY + Math.floor((h - eh) / 2) + 2;
      fillRect(leftX + 2, y, w, eh, 1); fillRect(rightX - 2, y, w, eh, 1);
      const by = Math.min(OLED_H - 6, baseY + h + 1);
      for (let k = 0; k < 3; k++) {
        fillRect(leftX - 3 + k * 4, by, 2, 2, 1); fillRect(leftX - 4 + k * 4, by + 2, 2, 2, 1);
        fillRect(rightX + w - 7 + k * 4, by, 2, 2, 1); fillRect(rightX + w - 8 + k * 4, by + 2, 2, 2, 1);
      }
      break;
    }
    case 'FACE_ANGRY': {
      const shake = (Math.floor(now / 130) % 2 === 0) ? -1 : 1;
      const aw = w + 2;
      fillRect(leftX - 1 + shake, baseY, aw, h, 1); fillRect(rightX - 1 + shake, baseY, aw, h, 1);
      const cut = Math.max(4, Math.min(7, Math.floor(h / 3)));
      for (let r = 0; r < cut; r++) {
        const cutW = Math.floor(((cut - r) * aw) / (cut + 1));
        fillRect(leftX - 1 + shake + aw - cutW, baseY + r, cutW, 1, 0);
        fillRect(rightX - 1 + shake, baseY + r, cutW, 1, 0);
      }
      break;
    }
    case 'FACE_COMFORT': {
      const eh = Math.min(blinkH, Math.max(10, h - 2));
      const y = baseY + Math.floor((h - eh) / 2) + 1;
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      for (let r = 0; r < 4; r++) {
        const cw = 4 - r;
        fillRect(leftX, y + r, cw, 1, 0); fillRect(rightX + w - cw, y + r, cw, 1, 0);
      }
      drawBitmap(cx - 3, (Math.floor(now / 520) % 2 === 0) ? 14 : 16, BMP_HEART_SM);
      break;
    }
    case 'FACE_SLEEP': {
      const eh = t < 280 ? Math.max(4, Math.floor(h * 0.45)) : (t < 560 ? 4 : 2);
      const breathe = (Math.floor(now / 1100) % 2 === 0) ? 0 : 1;
      const y = baseY + Math.floor((h - eh) / 2) + 3 + breathe;
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      const zp = Math.floor(now / 480) % 4;
      if (zp >= 1) drawBitmap(OLED_W - 18, 15 - zp, BMP_Z_SM);
      if (zp >= 2) drawBitmap(OLED_W - 11, 7 - (zp - 2), BMP_Z_BIG);
      break;
    }
    case 'FACE_PARTY': {
      const bounce = (Math.floor(now / 200) % 2 === 0) ? -2 : 1;
      drawHappyEye(leftX, baseY + bounce, w, h); drawHappyEye(rightX, baseY + bounce, w, h);
      const ph = Math.floor(now / 220) % 3;
      const pts = [
        [[6,6],[13,22],[cx-4,6],[cx+6,23],[OLED_W-10,7],[OLED_W-15,21]],
        [[9,14],[5,23],[cx+3,8],[cx-8,22],[OLED_W-7,15],[OLED_W-12,5]],
        [[7,8],[14,12],[cx-2,23],[cx+8,6],[OLED_W-9,22],[OLED_W-14,11]],
      ][ph];
      pts.forEach(([px, py], i) => fillRect(px, py, i % 2 === 0 ? 3 : 2, 2, 1));
      drawBitmap(cx - 2, ph === 1 ? 11 : 13, BMP_SPARK_SM);
      break;
    }
    case 'FACE_TEARY': {
      const quiver = (Math.floor(now / 180) % 2 === 0) ? 0 : 1;
      const eh = Math.min(blinkH, Math.max(10, h - 2));
      const y = baseY + Math.floor((h - eh) / 2);
      fillRect(leftX, y, w, eh, 1); fillRect(rightX, y, w, eh, 1);
      for (let r = 0; r < 5; r++) {
        const cw = 5 - r;
        fillRect(leftX, y + r, cw, 1, 0); fillRect(rightX + w - cw, y + r, cw, 1, 0);
      }
      if (eh >= 10) {
        fillRect(leftX + 3, y + eh - 5 + (quiver ? 0 : -1), 3, 2, 0);
        fillRect(rightX + w - 6, y + eh - 5 + (quiver ? 0 : -1), 3, 2, 0);
      }
      const dropL = Math.floor((now / 260) % 6), dropR = Math.floor(((now + 780) / 260) % 6);
      if (y + eh + dropL <= OLED_H - 5) drawBitmap(leftX + 2, y + eh + dropL, BMP_DROP_SM);
      if (y + eh + dropR <= OLED_H - 5) drawBitmap(rightX + w - 5, y + eh + dropR, BMP_DROP_SM);
      fillRect(cx - 5, 23 + quiver, 4, 2, 1); fillRect(cx - 1, 22 + quiver, 2, 2, 1); fillRect(cx + 1, 23 + quiver, 4, 2, 1);
      break;
    }
    case 'FACE_CRY': {
      const shake = (Math.floor(now / 110) % 2 === 0) ? -1 : 1;
      drawWinkChevron(leftX + shake, baseY - 2, w, h - 2, true);
      drawWinkChevron(rightX + shake, baseY - 2, w, h - 2, false);
      const phase = Math.floor(now / 120) % 4;
      for (let row = 17; row <= 27; row += 2) {
        if (((row + phase) % 4) < 3) {
          fillRect(leftX + 3, row, 3, 2, 1); fillRect(leftX + 8, row, 2, 2, 1);
          fillRect(rightX + 4, row, 2, 2, 1); fillRect(rightX + 8, row, 3, 2, 1);
        }
      }
      fillRect(cx - 5, 20, 10, 6, 1); fillRect(cx - 3, 22, 6, 3, 0);
      break;
    }
    case 'FACE_SWEAT': {
      const eh = Math.min(blinkH, Math.max(10, h - 2));
      const y = baseY + Math.floor((h - eh) / 2);
      fillRect(leftX + 2, y, w, eh, 1); fillRect(rightX + 2, y, w, eh, 1);
      if (eh >= 10) { fillRect(leftX + 2, y, 4, 3, 0); fillRect(rightX + 2, y, 4, 3, 0); }
      drawBitmap(OLED_W - 14, 4 + Math.floor((now / 320) % 8), BMP_SWEAT_DROP);
      fillRect(cx - 8, 24, 3, 2, 1); fillRect(cx - 2, 24, 3, 2, 1); fillRect(cx + 4, 24, 3, 2, 1);
      break;
    }
    case 'FACE_DIZZY': {
      const alt = (Math.floor(now / 180) % 2 === 0);
      const sy = Math.max(2, baseY + Math.floor((h - 16) / 2));
      drawBitmap(leftX + Math.floor((w - 16) / 2), sy + (alt ? 0 : 1), alt ? BMP_SWIRL_A : BMP_SWIRL_B);
      drawBitmap(rightX + Math.floor((w - 16) / 2), sy + (alt ? 1 : 0), alt ? BMP_SWIRL_B : BMP_SWIRL_A);
      const wave = alt ? 0 : 1;
      for (let i = 0; i < 6; i++) fillRect(cx - 11 + i * 4, 24 + ((i + wave) % 2), 3, 2, 1);
      break;
    }
    case 'FACE_CODING': {
      const eh = Math.max(8, h - 6);
      const scanX = (Math.floor(now / 260) % 3) - 1;
      const y = Math.max(4, baseY - 2);
      fillRect(leftX + scanX * 2, y, w, eh, 1); fillRect(rightX + scanX * 2, y, w, eh, 1);
      const tap = Math.floor(now / 130) % 2;
      fillRect(cx - 14, 24, 28, 3, 1);
      fillRect(cx - 12, 25, 4, 1, 0); fillRect(cx - 5, 25, 4, 1, 0); fillRect(cx + 2, 25, 4, 1, 0); fillRect(cx + 9, 25, 3, 1, 0);
      fillRect(cx - 10, tap === 0 ? 19 : 21, 5, 3, 1); fillRect(cx + 5, tap === 0 ? 21 : 19, 5, 3, 1);
      const ln = Math.floor(now / 220) % 3;
      fillRect(6, 7 + ln * 5, 8, 2, 1); fillRect(6, 10 + ln * 5, 5, 2, 1);
      fillRect(OLED_W - 14, 17 - ln * 4, 8, 2, 1);
      break;
    }
    case 'FACE_COFFEE': {
      const bob = (Math.floor(now / 900) % 2 === 0) ? 0 : 1;
      const y = baseY + 4 + bob;
      fillRect(leftX, y, w, 6, 1); fillRect(rightX, y, w, 6, 1);
      fillRect(leftX + 2, y + 4, w - 4, 2, 0); fillRect(rightX + 2, y + 4, w - 4, 2, 0);
      drawBitmap(cx - 6, 19, BMP_CUP);
      const st = Math.floor(now / 360) % 2;
      fillRect(cx - 4 + st, 12, 2, 2, 1); fillRect(cx - 3 - st, 15, 2, 2, 1);
      fillRect(cx + 1 - st, 11, 2, 2, 1); fillRect(cx + 2 + st, 14, 2, 2, 1);
      break;
    }
  }
}

// Mirror 2D canvas + RGBA buffer for WebGL texture
const mirrorCv = document.getElementById('oledMirror');
const mirrorCtx = mirrorCv.getContext('2d');
const oledTexPixels = new Uint8Array(OLED_W * OLED_H * 4);

function syncOledOutputs() {
  // 1) 2D Mirror Canvas (3x crisp grid)
  mirrorCtx.fillStyle = '#050608';
  mirrorCtx.fillRect(0, 0, mirrorCv.width, mirrorCv.height);
  mirrorCtx.fillStyle = '#0d1016';
  for (let y = 0; y < OLED_H; y++) {
    for (let x = 0; x < OLED_W; x++) {
      const on = fb[y * OLED_W + x];
      const idx = (y * OLED_W + x) * 4;
      if (on) {
        oledTexPixels[idx]     = 250;
        oledTexPixels[idx + 1] = 252;
        oledTexPixels[idx + 2] = 255;
        oledTexPixels[idx + 3] = 255;
      } else {
        oledTexPixels[idx]     = 10;
        oledTexPixels[idx + 1] = 11;
        oledTexPixels[idx + 2] = 15;
        oledTexPixels[idx + 3] = 255;
        mirrorCtx.fillRect(x * 3 + 0.5, y * 3 + 0.5, 2.2, 2.2);
      }
    }
  }
  mirrorCtx.fillStyle = '#f8fbff';
  for (let y = 0; y < OLED_H; y++) {
    for (let x = 0; x < OLED_W; x++) {
      if (fb[y * OLED_W + x]) mirrorCtx.fillRect(x * 3 + 0.25, y * 3 + 0.25, 2.5, 2.5);
    }
  }
}

// ==================== 5. PURE ZERO-CDN WEBGL 3D STUDIO RENDERER ====================
const glCanvas = document.getElementById('glCanvas');
const gl = glCanvas.getContext('webgl', { antialias: true, alpha: true, preserveDrawingBuffer: false });

// Minimal 4x4 Column-Major Matrix Math
function m4Identity() {
  return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]);
}
function m4Mul(a, b) {
  const out = new Float32Array(16);
  for (let c = 0; c < 4; c++) {
    for (let r = 0; r < 4; r++) {
      out[c * 4 + r] =
        a[0 * 4 + r] * b[c * 4 + 0] +
        a[1 * 4 + r] * b[c * 4 + 1] +
        a[2 * 4 + r] * b[c * 4 + 2] +
        a[3 * 4 + r] * b[c * 4 + 3];
    }
  }
  return out;
}
function m4Translate(x, y, z) {
  const m = m4Identity();
  m[12] = x; m[13] = y; m[14] = z;
  return m;
}
function m4RotX(a) {
  const c = Math.cos(a), s = Math.sin(a), m = m4Identity();
  m[5] = c; m[6] = s; m[9] = -s; m[10] = c;
  return m;
}
function m4RotY(a) {
  const c = Math.cos(a), s = Math.sin(a), m = m4Identity();
  m[0] = c; m[2] = -s; m[8] = s; m[10] = c;
  return m;
}
function m4RotZ(a) {
  const c = Math.cos(a), s = Math.sin(a), m = m4Identity();
  m[0] = c; m[1] = s; m[4] = -s; m[5] = c;
  return m;
}
function m4PivotTransform(pivot, rx, ry, rz, tx, ty, tz) {
  const [px, py, pz] = pivot;
  let m = m4Translate(px + tx, py + ty, pz + tz);
  if (rz) m = m4Mul(m, m4RotZ(rz));
  if (ry) m = m4Mul(m, m4RotY(ry));
  if (rx) m = m4Mul(m, m4RotX(rx));
  m = m4Mul(m, m4Translate(-px, -py, -pz));
  return m;
}
function m4Perspective(fovRad, aspect, near, far) {
  const f = 1 / Math.tan(fovRad / 2);
  const nf = 1 / (near - far);
  const m = new Float32Array(16);
  m[0] = f / aspect;
  m[5] = f;
  m[10] = (far + near) * nf;
  m[11] = -1;
  m[14] = (2 * far * near) * nf;
  return m;
}
function m4LookAt(eye, target, up) {
  let zx = eye[0] - target[0], zy = eye[1] - target[1], zz = eye[2] - target[2];
  let len = Math.hypot(zx, zy, zz) || 1;
  zx /= len; zy /= len; zz /= len;
  let xx = up[1] * zz - up[2] * zy;
  let xy = up[2] * zx - up[0] * zz;
  let xz = up[0] * zy - up[1] * zx;
  len = Math.hypot(xx, xy, xz) || 1;
  xx /= len; xy /= len; xz /= len;
  const yx = zy * xz - zz * xy;
  const yy = zz * xx - zx * xz;
  const yz = zx * xy - zy * xx;
  return new Float32Array([
    xx, yx, zx, 0,
    xy, yy, zy, 0,
    xz, yz, zz, 0,
    -(xx * eye[0] + xy * eye[1] + xz * eye[2]),
    -(yx * eye[0] + yy * eye[1] + yz * eye[2]),
    -(zx * eye[0] + zy * eye[1] + zz * eye[2]),
    1,
  ]);
}
function hexToRgb(hex) {
  const h = (hex || '#cccccc').replace('#', '');
  const n = parseInt(h.length === 3 ? h.split('').map(c => c + c).join('') : h, 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
}

const camera = {
  // Blender coords: -Y is front, +Z is up.
  // yaw=0 looks from -Y toward +Y; yaw=-0.38 shows cute 3/4 view matching reference!
  yaw: -0.34,
  pitch: 0.24,
  dist: 355,
  targetYaw: -0.34,
  targetPitch: 0.24,
  targetDist: 355,
  target: [0, 0, 44],
  turntable: false,
  dragging: false,
  lastX: 0,
  lastY: 0,
};

let glRes = null;

function compileShader(type, src) {
  const s = gl.createShader(type);
  gl.shaderSource(s, src);
  gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
    throw new Error(gl.getShaderInfoLog(s));
  }
  return s;
}
function createProgram(vsSrc, fsSrc) {
  const p = gl.createProgram();
  gl.attachShader(p, compileShader(gl.VERTEX_SHADER, vsSrc));
  gl.attachShader(p, compileShader(gl.FRAGMENT_SHADER, fsSrc));
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
    throw new Error(gl.getProgramInfoLog(p));
  }
  return p;
}

function initWebGL() {
  if (!gl) {
    document.getElementById('webglFallback').style.display = 'flex';
    return;
  }

  // 1) Matte/Studio Lit Mesh Shader
  const meshVS = `
    attribute vec3 aPos;
    attribute vec3 aNorm;
    uniform mat4 uProj;
    uniform mat4 uView;
    uniform mat4 uModel;
    varying vec3 vNorm;
    varying vec3 vWorldPos;
    void main() {
      vec4 wp = uModel * vec4(aPos, 1.0);
      vWorldPos = wp.xyz;
      vNorm = normalize(mat3(uModel) * aNorm);
      gl_Position = uProj * uView * wp;
    }
  `;
  const meshFS = `
    precision mediump float;
    varying vec3 vNorm;
    varying vec3 vWorldPos;
    uniform vec3 uColor;
    uniform float uRoughness;
    uniform vec3 uEyePos;
    void main() {
      vec3 N = normalize(vNorm);
      vec3 V = normalize(uEyePos - vWorldPos);
      // Warm studio key light (front-right-top)
      vec3 L1 = normalize(vec3(0.48, -0.76, 0.85));
      // Cool fill light (left-front)
      vec3 L2 = normalize(vec3(-0.75, -0.45, 0.35));
      // Soft rim light (back-top)
      vec3 L3 = normalize(vec3(0.0, 0.85, 0.55));

      float diff1 = max(dot(N, L1), 0.0);
      float diff2 = max(dot(N, L2), 0.0);
      float diff3 = max(dot(N, L3), 0.0);

      // Hemisphere studio bounce (warm floor below, soft bright studio above)
      float hemi = N.z * 0.5 + 0.5;
      vec3 ambient = mix(vec3(0.30, 0.27, 0.25), vec3(0.44, 0.43, 0.42), hemi);

      vec3 H1 = normalize(L1 + V);
      float shininess = mix(48.0, 14.0, uRoughness);
      float spec = pow(max(dot(N, H1), 0.0), shininess) * mix(0.28, 0.08, uRoughness);
      float fres = pow(1.0 - max(dot(N, V), 0.0), 3.0) * 0.14;

      vec3 col = uColor * (ambient + diff1 * vec3(0.76, 0.74, 0.71) + diff2 * vec3(0.24, 0.26, 0.30) + diff3 * vec3(0.20, 0.20, 0.22));
      col += vec3(1.0, 0.98, 0.95) * (spec + fres);

      // Gentle ground-bounce darkening near Z=0
      float ao = smoothstep(-2.0, 26.0, vWorldPos.z) * 0.14 + 0.86;
      col *= ao;

      gl_FragColor = vec4(col, 1.0);
    }
  `;

  // 2) Glowing Live OLED Screen Shader
  const oledVS = `
    attribute vec3 aPos;
    attribute vec2 aUV;
    uniform mat4 uProj;
    uniform mat4 uView;
    uniform mat4 uModel;
    varying vec2 vUV;
    void main() {
      vUV = aUV;
      gl_Position = uProj * uView * uModel * vec4(aPos, 1.0);
    }
  `;
  const oledFS = `
    precision mediump float;
    varying vec2 vUV;
    uniform sampler2D uTex;
    void main() {
      vec4 tex = texture2D(uTex, vUV);
      // Subtle pixel sheen + crisp white OLED emission
      vec3 c = tex.rgb;
      gl_FragColor = vec4(c, 1.0);
    }
  `;

  // 3) Soft Studio Contact Shadow Shader
  const floorVS = `
    attribute vec3 aPos;
    attribute vec2 aUV;
    uniform mat4 uProj;
    uniform mat4 uView;
    varying vec2 vUV;
    void main() {
      vUV = aUV;
      gl_Position = uProj * uView * vec4(aPos, 1.0);
    }
  `;
  const floorFS = `
    precision mediump float;
    varying vec2 vUV;
    void main() {
      vec2 p = vUV * 2.0 - 1.0;
      float d = length(vec2(p.x * 0.92, p.y * 1.15));
      float core = smoothstep(0.95, 0.15, d) * 0.24;
      float halo = smoothstep(1.0, 0.0, d) * 0.10;
      gl_FragColor = vec4(0.16, 0.13, 0.10, core + halo);
    }
  `;

  const meshProg = createProgram(meshVS, meshFS);
  const oledProg = createProgram(oledVS, oledFS);
  const floorProg = createProgram(floorVS, floorFS);

  // Floor shadow quad at Z = -0.3
  const fSize = 155;
  const fPos = new Float32Array([-fSize,-fSize,-0.3, fSize,-fSize,-0.3, fSize,fSize,-0.3, -fSize,-fSize,-0.3, fSize,fSize,-0.3, -fSize,fSize,-0.3]);
  const fUV  = new Float32Array([0,0, 1,0, 1,1, 0,0, 1,1, 0,1]);
  const floorPosBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, floorPosBuf);
  gl.bufferData(gl.ARRAY_BUFFER, fPos, gl.STATIC_DRAW);
  const floorUvBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, floorUvBuf);
  gl.bufferData(gl.ARRAY_BUFFER, fUV, gl.STATIC_DRAW);

  // OLED dynamic texture
  const oledTex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, oledTex);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);

  glRes = {
    meshProg, oledProg, floorProg,
    floorPosBuf, floorUvBuf,
    oledTex,
    oledPosBuf: gl.createBuffer(),
    oledUvBuf: gl.createBuffer(),
    parts: [],
    pivots: null,
  };

  loadMeshData(DEFAULT_CRAB_MESH, false);
}

// Compute smooth normals per vertex for organic plastic finish
function buildPartBuffers(part) {
  const verts = part.v;
  const tris = part.t;
  const vCount = verts.length;
  const accNorm = new Float32Array(vCount * 3);

  for (let i = 0; i < tris.length; i++) {
    const [i0, i1, i2] = tris[i];
    const a = verts[i0], b = verts[i1], c = verts[i2];
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const nx = uy * vz - uz * vy;
    const ny = uz * vx - ux * vz;
    const nz = ux * vy - uy * vx;
    accNorm[i0 * 3] += nx; accNorm[i0 * 3 + 1] += ny; accNorm[i0 * 3 + 2] += nz;
    accNorm[i1 * 3] += nx; accNorm[i1 * 3 + 1] += ny; accNorm[i1 * 3 + 2] += nz;
    accNorm[i2 * 3] += nx; accNorm[i2 * 3 + 1] += ny; accNorm[i2 * 3 + 2] += nz;
  }

  const posArr = new Float32Array(tris.length * 9);
  const nrmArr = new Float32Array(tris.length * 9);
  for (let i = 0; i < tris.length; i++) {
    const [i0, i1, i2] = tris[i];
    const a = verts[i0], b = verts[i1], c = verts[i2];
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    let fnx = uy * vz - uz * vy, fny = uz * vx - ux * vz, fnz = ux * vy - uy * vx;
    const fl = Math.hypot(fnx, fny, fnz) || 1;
    fnx /= fl; fny /= fl; fnz /= fl;

    const idxs = [i0, i1, i2];
    for (let k = 0; k < 3; k++) {
      const vi = idxs[k];
      const v = verts[vi];
      const o = i * 9 + k * 3;
      posArr[o] = v[0]; posArr[o + 1] = v[1]; posArr[o + 2] = v[2];
      let sx = accNorm[vi * 3], sy = accNorm[vi * 3 + 1], sz = accNorm[vi * 3 + 2];
      const sl = Math.hypot(sx, sy, sz) || 1;
      sx /= sl; sy /= sl; sz /= sl;
      // Preserve crisp mechanical creases if vertex normal deviates > 42 deg from face normal
      const dot = sx * fnx + sy * fny + sz * fnz;
      if (dot > 0.74) {
        nrmArr[o] = sx; nrmArr[o + 1] = sy; nrmArr[o + 2] = sz;
      } else {
        nrmArr[o] = fnx; nrmArr[o + 1] = fny; nrmArr[o + 2] = fnz;
      }
    }
  }

  const posBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
  gl.bufferData(gl.ARRAY_BUFFER, posArr, gl.STATIC_DRAW);

  const nrmBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, nrmBuf);
  gl.bufferData(gl.ARRAY_BUFFER, nrmArr, gl.STATIC_DRAW);

  const isScreen = part.group === 'screen';
  return {
    name: part.name,
    group: part.group || 'body',
    color: hexToRgb(part.color),
    roughness: isScreen ? 0.12 : (part.color === '#25282c' || part.color === '#23262a' ? 0.72 : 0.48),
    posBuf,
    nrmBuf,
    vertCount: tris.length * 3,
  };
}

function loadMeshData(meshObj, isCustom) {
  if (!glRes) return;
  // Release previous buffers
  glRes.parts.forEach(p => { gl.deleteBuffer(p.posBuf); gl.deleteBuffer(p.nrmBuf); });
  glRes.parts = [];

  const parts = meshObj.parts || [];
  let minScreenY = null;
  let screenCenterX = 0, screenCenterZ = 60.2;
  let minZ = 1e9, maxZ = -1e9;

  parts.forEach(part => {
    if (!part.v || !part.t || !part.t.length) return;
    glRes.parts.push(buildPartBuffers(part));
    for (const v of part.v) {
      if (v[2] < minZ) minZ = v[2];
      if (v[2] > maxZ) maxZ = v[2];
    }
    if (part.group === 'screen') {
      let sxMin = 1e9, sxMax = -1e9, syMin = 1e9, szMin = 1e9, szMax = -1e9;
      for (const v of part.v) {
        if (v[0] < sxMin) sxMin = v[0]; if (v[0] > sxMax) sxMax = v[0];
        if (v[1] < syMin) syMin = v[1];
        if (v[2] < szMin) szMin = v[2]; if (v[2] > szMax) szMax = v[2];
      }
      minScreenY = syMin;
      screenCenterX = (sxMin + sxMax) * 0.5;
      screenCenterZ = (szMin + szMax) * 0.5;
    }
  });

  const piv = meshObj.pivots_mm || {};
  const oc = piv.oled_center || [screenCenterX, (minScreenY !== null ? minScreenY - 0.35 : -55.2), screenCenterZ];
  const oY = minScreenY !== null ? (minScreenY - 0.35) : oc[1];
  const oSize = piv.oled_size_mm || [58.0, 14.5];
  const hw = oSize[0] * 0.5, hh = oSize[1] * 0.5;
  const cx = oc[0], cz = oc[2];

  // Facing -Y (viewer looking from -Y toward +Y: viewer's left is -X, viewer's right is +X!)
  // Wait: when looking from -Y toward +Y with +Z up:
  // Right vector = cross(forward(+Y), up(+Z)) = (+X)! So -X is viewer's LEFT (u=0), +X is viewer's RIGHT (u=1)!
  const oPos = new Float32Array([
    cx - hw, oY, cz + hh,
    cx + hw, oY, cz + hh,
    cx + hw, oY, cz - hh,
    cx - hw, oY, cz + hh,
    cx + hw, oY, cz - hh,
    cx - hw, oY, cz - hh,
  ]);
  const oUV = new Float32Array([
    0, 0,  1, 0,  1, 1,
    0, 0,  1, 1,  0, 1,
  ]);
  gl.bindBuffer(gl.ARRAY_BUFFER, glRes.oledPosBuf);
  gl.bufferData(gl.ARRAY_BUFFER, oPos, gl.STATIC_DRAW);
  gl.bindBuffer(gl.ARRAY_BUFFER, glRes.oledUvBuf);
  gl.bufferData(gl.ARRAY_BUFFER, oUV, gl.STATIC_DRAW);

  glRes.pivots = {
    body_center: piv.body_center || [0, 2, (minZ + maxZ) * 0.5],
    arm_r_pivot: piv.arm_r_pivot || [-74, -34, 44.5],
    arm_l_pivot: piv.arm_l_pivot || [74, -34, 44.5],
  };

  const triCount = meshObj.total_tris || parts.reduce((s, p) => s + (p.t ? p.t.length : 0), 0);
  const srcName = (meshObj.source_blend || 'custom.json').replace(/\.blend$/i, '');
  document.getElementById('chipMeshInfo').textContent = `${isCustom ? '已热替换：' : '默认母版：'}${srcName} · ${triCount.toLocaleString()} 三角面`;
  document.getElementById('hdrModelBadge').textContent = isCustom ? `模型：${srcName} (热替换)` : '模型：v5.3 默认';
  document.getElementById('btnResetMesh').classList.toggle('hidden', !isCustom);
}

// Compute 3D semantic pose matrices from motion_intent
function computeGroupMatrices(now) {
  const piv = glRes.pivots;
  const ident = m4Identity();
  if (app.stopLatched || app.motion === 'ACT_STOP_HOLD' || app.motion === 'ACT_NONE') {
    return { body: ident, screen: ident, arm_r: ident, arm_l: ident, rear: ident };
  }
  const dt = (now - app.motionStartMs) / 1000;
  let bodyRx = 0, bodyRy = 0, bodyRz = 0, bodyTx = 0, bodyTy = 0, bodyTz = 0;
  let armRRx = 0, armRRy = 0, armRRz = 0;
  let armLRx = 0, armLRy = 0, armLRz = 0;

  switch (app.motion) {
    case 'ACT_IDLE_BREATHE': {
      bodyTz = Math.sin(dt * 2.1) * 1.1;
      break;
    }
    case 'ACT_WAVE_RIGHT': {
      bodyTz = Math.sin(dt * 4.5) * 1.4;
      bodyRy = Math.sin(dt * 4.5) * 0.04;
      armRRy = Math.sin(dt * 7.2) * 0.28 + 0.12;
      armRRz = Math.sin(dt * 3.6) * 0.10;
      break;
    }
    case 'ACT_HAPPY_BOUNCE': {
      const b = Math.abs(Math.sin(dt * 6.0));
      bodyTz = b * 5.2;
      armRRy = b * 0.22;
      armLRy = -b * 0.12;
      break;
    }
    case 'ACT_CELEBRATE_CLAWS': {
      const b = Math.abs(Math.sin(dt * 7.0));
      bodyTz = b * 6.0;
      armRRy = 0.24 + Math.sin(dt * 8.5) * 0.24;
      armLRy = -0.34 - Math.sin(dt * 8.5) * 0.22;
      break;
    }
    case 'ACT_CURIOUS_TILT': {
      const s = Math.sin(dt * 2.4);
      bodyRy = s * 0.12;
      bodyRx = 0.04;
      armRRy = s * 0.08;
      break;
    }
    case 'ACT_SHY_TUCK': {
      const s = 0.5 + 0.5 * Math.sin(dt * 2.6);
      bodyTz = -2.4 * s;
      bodyRx = -0.06 * s;
      armRRz = -0.14 * s;
      armLRz = 0.12 * s;
      break;
    }
    case 'ACT_COMFORT_NOD': {
      bodyRx = Math.sin(dt * 3.2) * 0.09;
      bodyTz = Math.sin(dt * 3.2) * 1.2;
      break;
    }
    case 'ACT_SLEEP_SETTLE': {
      bodyTz = -3.8 + Math.sin(dt * 1.3) * 0.8;
      bodyRx = -0.05;
      break;
    }
  }

  const bodyM = m4PivotTransform(piv.body_center, bodyRx, bodyRy, bodyRz, bodyTx, bodyTy, bodyTz);
  const armRM = m4Mul(bodyM, m4PivotTransform(piv.arm_r_pivot, armRRx, armRRy, armRRz, 0, 0, 0));
  const armLM = m4Mul(bodyM, m4PivotTransform(piv.arm_l_pivot, armLRx, armLRy, armLRz, 0, 0, 0));
  return { body: bodyM, screen: bodyM, arm_r: armRM, arm_l: armLM, rear: ident };
}

function render3D(now) {
  if (!gl || !glRes) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = Math.floor(glCanvas.clientWidth * dpr);
  const h = Math.floor(glCanvas.clientHeight * dpr);
  if (glCanvas.width !== w || glCanvas.height !== h) {
    glCanvas.width = w; glCanvas.height = h;
  }
  gl.viewport(0, 0, w, h);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.DEPTH_TEST);

  // Smooth camera damping
  if (camera.turntable && !camera.dragging) camera.targetYaw += 0.0055;
  camera.yaw += (camera.targetYaw - camera.yaw) * 0.14;
  camera.pitch += (camera.targetPitch - camera.pitch) * 0.14;
  camera.dist += (camera.targetDist - camera.dist) * 0.14;

  const cp = Math.cos(camera.pitch), sp = Math.sin(camera.pitch);
  const eye = [
    camera.target[0] + camera.dist * cp * Math.sin(camera.yaw),
    camera.target[1] - camera.dist * cp * Math.cos(camera.yaw),
    camera.target[2] + camera.dist * sp,
  ];

  const proj = m4Perspective(34 * Math.PI / 180, w / Math.max(1, h), 10, 2200);
  const view = m4LookAt(eye, camera.target, [0, 0, 1]);

  // 1) Soft studio floor contact shadow
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
  gl.depthMask(false);
  gl.useProgram(glRes.floorProg);
  gl.uniformMatrix4fv(gl.getUniformLocation(glRes.floorProg, 'uProj'), false, proj);
  gl.uniformMatrix4fv(gl.getUniformLocation(glRes.floorProg, 'uView'), false, view);
  const faPos = gl.getAttribLocation(glRes.floorProg, 'aPos');
  const faUV = gl.getAttribLocation(glRes.floorProg, 'aUV');
  gl.bindBuffer(gl.ARRAY_BUFFER, glRes.floorPosBuf);
  gl.enableVertexAttribArray(faPos);
  gl.vertexAttribPointer(faPos, 3, gl.FLOAT, false, 0, 0);
  gl.bindBuffer(gl.ARRAY_BUFFER, glRes.floorUvBuf);
  gl.enableVertexAttribArray(faUV);
  gl.vertexAttribPointer(faUV, 2, gl.FLOAT, false, 0, 0);
  gl.drawArrays(gl.TRIANGLES, 0, 6);
  gl.depthMask(true);
  gl.disable(gl.BLEND);

  // 2) Draw 11 real crab mesh parts
  const mats = computeGroupMatrices(now);
  gl.useProgram(glRes.meshProg);
  gl.uniformMatrix4fv(gl.getUniformLocation(glRes.meshProg, 'uProj'), false, proj);
  gl.uniformMatrix4fv(gl.getUniformLocation(glRes.meshProg, 'uView'), false, view);
  gl.uniform3fv(gl.getUniformLocation(glRes.meshProg, 'uEyePos'), eye);
  const uModel = gl.getUniformLocation(glRes.meshProg, 'uModel');
  const uColor = gl.getUniformLocation(glRes.meshProg, 'uColor');
  const uRough = gl.getUniformLocation(glRes.meshProg, 'uRoughness');
  const aPos = gl.getAttribLocation(glRes.meshProg, 'aPos');
  const aNorm = gl.getAttribLocation(glRes.meshProg, 'aNorm');

  for (const part of glRes.parts) {
    const modelM = mats[part.group] || mats.body;
    gl.uniformMatrix4fv(uModel, false, modelM);
    gl.uniform3fv(uColor, part.color);
    gl.uniform1f(uRough, part.roughness);
    gl.bindBuffer(gl.ARRAY_BUFFER, part.posBuf);
    gl.enableVertexAttribArray(aPos);
    gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, part.nrmBuf);
    gl.enableVertexAttribArray(aNorm);
    gl.vertexAttribPointer(aNorm, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, part.vertCount);
  }

  // 3) Draw Live 128x32 OLED Textured Quad on Front Visor
  gl.useProgram(glRes.oledProg);
  gl.uniformMatrix4fv(gl.getUniformLocation(glRes.oledProg, 'uProj'), false, proj);
  gl.uniformMatrix4fv(gl.getUniformLocation(glRes.oledProg, 'uView'), false, view);
  gl.uniformMatrix4fv(gl.getUniformLocation(glRes.oledProg, 'uModel'), false, mats.screen);
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D, glRes.oledTex);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, OLED_W, OLED_H, 0, gl.RGBA, gl.UNSIGNED_BYTE, oledTexPixels);
  gl.uniform1i(gl.getUniformLocation(glRes.oledProg, 'uTex'), 0);

  const oaPos = gl.getAttribLocation(glRes.oledProg, 'aPos');
  const oaUV = gl.getAttribLocation(glRes.oledProg, 'aUV');
  gl.bindBuffer(gl.ARRAY_BUFFER, glRes.oledPosBuf);
  gl.enableVertexAttribArray(oaPos);
  gl.vertexAttribPointer(oaPos, 3, gl.FLOAT, false, 0, 0);
  gl.bindBuffer(gl.ARRAY_BUFFER, glRes.oledUvBuf);
  gl.enableVertexAttribArray(oaUV);
  gl.vertexAttribPointer(oaUV, 2, gl.FLOAT, false, 0, 0);
  gl.drawArrays(gl.TRIANGLES, 0, 6);
}

// Orbit controls & camera presets
glCanvas.addEventListener('pointerdown', e => {
  camera.dragging = true;
  camera.lastX = e.clientX; camera.lastY = e.clientY;
  glCanvas.setPointerCapture(e.pointerId);
});
glCanvas.addEventListener('pointermove', e => {
  if (!camera.dragging) return;
  const dx = e.clientX - camera.lastX, dy = e.clientY - camera.lastY;
  camera.lastX = e.clientX; camera.lastY = e.clientY;
  camera.targetYaw -= dx * 0.008;
  camera.targetPitch = Math.max(-0.25, Math.min(1.25, camera.targetPitch + dy * 0.006));
});
glCanvas.addEventListener('pointerup', () => { camera.dragging = false; });
glCanvas.addEventListener('wheel', e => {
  e.preventDefault();
  camera.targetDist = Math.max(210, Math.min(560, camera.targetDist + e.deltaY * 0.35));
}, { passive: false });

function setCameraPreset(name) {
  camera.turntable = false;
  document.getElementById('btnTurntable').classList.remove('active');
  ['camHero','camFront','camLeft','camTop'].forEach(id => document.getElementById(id).classList.remove('active'));
  if (name === 'hero')  { camera.targetYaw = -0.34; camera.targetPitch = 0.24; camera.targetDist = 355; document.getElementById('camHero').classList.add('active'); }
  if (name === 'front') { camera.targetYaw =  0.00; camera.targetPitch = 0.06; camera.targetDist = 290; document.getElementById('camFront').classList.add('active'); }
  if (name === 'left')  { camera.targetYaw = -1.48; camera.targetPitch = 0.16; camera.targetDist = 365; document.getElementById('camLeft').classList.add('active'); }
  if (name === 'top')   { camera.targetYaw =  0.00; camera.targetPitch = 1.24; camera.targetDist = 390; document.getElementById('camTop').classList.add('active'); }
}
function toggleTurntable() {
  camera.turntable = !camera.turntable;
  document.getElementById('btnTurntable').classList.toggle('active', camera.turntable);
}

// ==================== 6. HOT-SWAP 3D MODEL (.json) ====================
function handleMeshFile(file) {
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const parsed = JSON.parse(reader.result);
      if (!parsed.parts || !Array.isArray(parsed.parts) || !parsed.parts.length) {
        alert('JSON 格式不匹配：需要包含 parts 网格数组（请用 export_demo_mesh.py 从新 .blend 导出）。');
        return;
      }
      loadMeshData(parsed, true);
      applyState({
        priority: 'P1_HARDWARE',
        face: 'FACE_PARTY',
        sfx: 'SFX_PARTY',
        motion: 'ACT_CELEBRATE_CLAWS',
        line: `热替换 3D 外观成功（${file.name}）！表情、音效、人设契约全部零返工直接沿用！`,
      });
    } catch (err) {
      alert('解析 3D 模型 JSON 失败：' + err.message);
    }
  };
  reader.readAsText(file, 'utf-8');
}
document.getElementById('meshFileInput').addEventListener('change', e => {
  handleMeshFile(e.target.files[0]);
  e.target.value = '';
});
const vpWrap = document.getElementById('viewportWrap');
vpWrap.addEventListener('dragover', e => { e.preventDefault(); vpWrap.classList.add('dragover'); });
vpWrap.addEventListener('dragleave', () => vpWrap.classList.remove('dragover'));
vpWrap.addEventListener('drop', e => {
  e.preventDefault();
  vpWrap.classList.remove('dragover');
  if (e.dataTransfer.files && e.dataTransfer.files[0]) handleMeshFile(e.dataTransfer.files[0]);
});
function resetDefaultMesh() {
  loadMeshData(DEFAULT_CRAB_MESH, false);
  applyState({
    priority: 'P1_HARDWARE',
    face: 'FACE_SURE',
    sfx: 'SFX_SURE',
    motion: 'ACT_COMFORT_NOD',
    line: '已恢复默认 v5.3 Sesame 工程外观母版。',
  });
}

// ==================== 7. ORCHESTRATION STATE ENGINE ====================
function applyState({ priority, face, sfx, motion, line, scenarioId = null, playSound = true }) {
  if (app.stopLatched && priority !== 'P0_SAFETY') {
    app.stopLatched = false;
    document.getElementById('btnStopP0').classList.remove('latched');
    document.getElementById('btnStopP0').textContent = '🛑 急停 STOP (P0)';
    document.getElementById('speechBar').classList.remove('p0-alert');
  }
  app.priority = priority || 'P3_EMOTION';
  app.face = face || 'FACE_IDLE';
  app.sfx = sfx || null;
  app.motion = motion || 'ACT_NONE';
  app.line = line || '';
  app.activeScenarioId = scenarioId;
  app.faceStartMs = performance.now();
  app.motionStartMs = performance.now();

  if (playSound && sfx) playSfxById(sfx);
  refreshUI();
}

function triggerScenario(scn) {
  clearFlowTimers();
  cancelCheckinCountdown();

  // Enforce Mode & Quiet Hours gates for P4_PROACTIVE
  if (scn.priority === 'P4_PROACTIVE') {
    if (app.quietHours) {
      applyState({
        priority: 'P5_IDLE',
        face: 'FACE_SLEEP',
        sfx: null,
        motion: 'ACT_SLEEP_SETTLE',
        line: '【静默窗拦截】当前处于 23:30–08:30 深夜静默窗，主动轻敲门已自动静音跳过（绝不催睡）。',
        scenarioId: scn.id,
        playSound: false,
      });
      return;
    }
    if (app.mode === 'focus_dnd') {
      applyState({
        priority: 'P5_IDLE',
        face: 'FACE_FOCUS',
        sfx: null,
        motion: 'ACT_NONE',
        line: '【勿扰模式拦截】当前在「心流·勿扰模式」，主动关心频率为 0，安静陪你干活。',
        scenarioId: scn.id,
        playSound: false,
      });
      return;
    }
    if (app.silentAfterMisses) {
      applyState({
        priority: 'P5_IDLE',
        face: 'FACE_FOCUS',
        sfx: null,
        motion: 'ACT_NONE',
        line: '【智能退避生效】已连续 2 次未回应，自动保持静默陪伴，直到你主动叫我。',
        scenarioId: scn.id,
        playSound: false,
      });
      return;
    }
  }

  if (scn.id === 'SCN_16_FOCUS_DND') {
    setPresenceMode('focus_dnd', false);
  } else if (scn.id === 'SCN_20_QUIET_NIGHT') {
    app.quietHours = true;
    document.getElementById('chkQuietHours').checked = true;
  } else if (scn.id === 'SCN_07_STOP_SAFE') {
    engageStopP0();
    return;
  }

  applyState({
    priority: scn.priority,
    face: scn.face_enum,
    sfx: scn.sfx_enum,
    motion: scn.motion_intent,
    line: scn.sample_line,
    scenarioId: scn.id,
    playSound: true,
  });

  if (scn.id === 'SCN_17_PROACTIVE_CHECKIN') {
    startCheckinCountdown();
  }
}

function replayCurrentScenario() {
  if (app.stopLatched) return;
  app.faceStartMs = performance.now();
  app.motionStartMs = performance.now();
  if (app.sfx) playSfxById(app.sfx);
}
function replayCurrentSfx() {
  if (app.sfx) playSfxById(app.sfx);
  else playSfxById('SFX_WAKE');
}

function engageStopP0() {
  clearFlowTimers();
  cancelCheckinCountdown();
  stopAudio();
  app.stopLatched = true;
  document.getElementById('btnStopP0').classList.add('latched');
  document.getElementById('btnStopP0').textContent = '✅ 解除 P0 急停锁定';
  document.getElementById('speechBar').classList.add('p0-alert');
  applyState({
    priority: 'P0_SAFETY',
    face: 'FACE_CALM',
    sfx: null,
    motion: 'ACT_STOP_HOLD',
    line: '【P0 安全急停已锁定】立即静音、冻结全部动作意图！点击红色按钮或任意新场景可解除。',
    scenarioId: 'SCN_07_STOP_SAFE',
    playSound: false,
  });
}
function toggleStopP0() {
  if (app.stopLatched) {
    app.stopLatched = false;
    document.getElementById('btnStopP0').classList.remove('latched');
    document.getElementById('btnStopP0').textContent = '🛑 急停 STOP (P0)';
    document.getElementById('speechBar').classList.remove('p0-alert');
    applyState({
      priority: 'P5_IDLE',
      face: app.mode === 'focus_dnd' ? 'FACE_FOCUS' : 'FACE_IDLE',
      sfx: 'SFX_SURE',
      motion: 'ACT_IDLE_BREATHE',
      line: '已解除急停锁定，恢复待命状态。',
    });
  } else {
    engageStopP0();
  }
}

// Presence Mode & Smart Backoff Sandbox
function setPresenceMode(mode, fireFeedback = true) {
  clearFlowTimers();
  cancelCheckinCountdown();
  app.mode = mode;
  ['companion', 'focus_dnd', 'care_chat'].forEach(m => {
    const el = document.getElementById('mode_' + m);
    el.classList.remove('active', 'calm-active');
    if (m === mode) el.classList.add(m === 'focus_dnd' ? 'calm-active' : 'active');
  });
  if (fireFeedback) {
    if (mode === 'companion') {
      applyState({ priority: 'P5_IDLE', face: 'FACE_IDLE', sfx: 'SFX_SURE', motion: 'ACT_IDLE_BREATHE', line: '已切回「默认·伴工模式」：干活搭档优先，每 90 分钟轻敲门，绝不催睡。' });
    } else if (mode === 'focus_dnd') {
      applyState({ priority: 'P5_IDLE', face: 'FACE_FOCUS', sfx: null, motion: 'ACT_NONE', line: '已切入「心流·勿扰模式」：主动打扰已清零，需要我随时直呼名字。', playSound: false });
    } else {
      applyState({ priority: 'P3_EMOTION', face: 'FACE_LOVE', sfx: 'SFX_LOVE', motion: 'ACT_HAPPY_BOUNCE', line: '进入「求贴贴·陪聊模式」啦！今天想聊设计、硬件还是随便吐槽？' });
    }
  }
  refreshBackoffUI();
}

function onQuietToggle() {
  app.quietHours = document.getElementById('chkQuietHours').checked;
  if (app.quietHours) {
    cancelCheckinCountdown();
    applyState({ priority: 'P5_IDLE', face: 'FACE_SLEEP', sfx: null, motion: 'ACT_SLEEP_SETTLE', line: '已进入 23:30–08:30 深夜静默窗：保持静音休眠，绝不催你去睡觉，你主动唤醒我才答话。', playSound: false });
  } else {
    applyState({ priority: 'P5_IDLE', face: app.mode === 'focus_dnd' ? 'FACE_FOCUS' : 'FACE_IDLE', sfx: 'SFX_WAKE', motion: 'ACT_IDLE_BREATHE', line: '已退出深夜静默窗，恢复日间交互策略。' });
  }
  refreshBackoffUI();
}

function triggerProactiveCheckin() {
  const scn = CRAB_ORCHESTRATION.scenarios.find(s => s.id === 'SCN_17_PROACTIVE_CHECKIN');
  if (scn) triggerScenario(scn);
}
function startCheckinCountdown() {
  app.checkinDeadlineMs = performance.now() + 10000;
  document.getElementById('countdownWrap').classList.add('active');
}
function cancelCheckinCountdown() {
  app.checkinDeadlineMs = 0;
  document.getElementById('countdownWrap').classList.remove('active');
}
function respondToCheckin() {
  cancelCheckinCountdown();
  app.missCount = 0;
  app.nextIntervalMin = 90;
  app.silentAfterMisses = false;
  applyState({
    priority: 'P3_EMOTION',
    face: 'FACE_HAPPY',
    sfx: 'SFX_HAPPY',
    motion: 'ACT_WAVE_RIGHT',
    line: '收到鲨鱼回应啦！退避计数已清零，继续陪你推进！',
  });
  refreshBackoffUI();
}
function fastForwardMiss() {
  if (!app.checkinDeadlineMs) return;
  handleCheckinTimeout();
}
function handleCheckinTimeout() {
  cancelCheckinCountdown();
  app.missCount += 1;
  if (app.missCount >= 2) {
    app.silentAfterMisses = true;
    app.nextIntervalMin = 0;
    applyState({
      priority: 'P5_IDLE',
      face: 'FACE_FOCUS',
      sfx: null,
      motion: 'ACT_NONE',
      line: '【第 2 次 10 秒未回应】已自动切换为静默陪伴，不再主动打扰，等你主动叫我再说话。',
      playSound: false,
    });
  } else {
    app.nextIntervalMin = 180;
    applyState({
      priority: 'P5_IDLE',
      face: 'FACE_FOCUS',
      sfx: null,
      motion: 'ACT_NONE',
      line: '【第 1 次 10 秒未回应】自动静音退回 FACE_FOCUS，下次轻敲门间隔延长至 180 分钟。',
      playSound: false,
    });
  }
  refreshBackoffUI();
}
function resetBackoffState() {
  cancelCheckinCountdown();
  app.missCount = 0;
  app.nextIntervalMin = 90;
  app.silentAfterMisses = false;
  refreshBackoffUI();
}
function refreshBackoffUI() {
  const modeNames = { companion: '默认·伴工模式', focus_dnd: '心流·勿扰模式', care_chat: '求贴贴·陪聊模式' };
  document.getElementById('modeStatusPill').textContent = `当前：${modeNames[app.mode]}${app.quietHours ? ' · 深夜静默' : ''}`;
  const allowText = app.quietHours
    ? '禁止（23:30–08:30 静默窗）'
    : (app.mode === 'focus_dnd' ? '禁止（心流勿扰）' : (app.silentAfterMisses ? '已暂停（连续 2 次未回应）' : '允许（轻敲门）'));
  const intText = app.silentAfterMisses ? '静默直到用户说话' : `${app.nextIntervalMin} min`;
  document.getElementById('backoffStats').textContent =
    `连续未回应：${app.missCount} / 2 · 下次轻敲间隔：${intText} · 主动权：${allowText} · 催睡规则：已永久关闭`;
}

// Full Voice Flow Sequence Demo
function runVoiceFlowDemo() {
  clearFlowTimers();
  cancelCheckinCountdown();
  const find = id => CRAB_ORCHESTRATION.scenarios.find(s => s.id === id);
  const steps = [
    [0,    find('SCN_02_WAKE')],
    [1300, find('SCN_03_LISTEN')],
    [2900, find('SCN_04_THINK')],
    [4700, find('SCN_05_TALK')],
    [6800, find('SCN_08_HAPPY')],
  ];
  steps.forEach(([delay, scn]) => {
    if (!scn) return;
    app.flowTimers.push(setTimeout(() => triggerScenario(scn), delay));
  });
}

// ==================== 8. UI RENDERING & INTERACTIONS ====================
function refreshUI() {
  const fObj = FACE_BY_ID[app.face] || FACES[0];
  document.getElementById('faceIdBadge').textContent = `${fObj.id} (#${fObj.idx})`;
  document.getElementById('chipMotion').textContent = `动作意图：${app.motion}`;
  document.getElementById('speechLine').textContent = app.line;
  document.getElementById('speechMeta').textContent =
    `${app.priority} · ${app.face} · ${app.sfx || '静音(NULL)'} · ${app.motion}`;
  document.getElementById('telePriority').textContent = app.priority;
  document.getElementById('teleFace').textContent = `${fObj.id} (${fObj.idx})`;
  document.getElementById('teleSfx').textContent = app.sfx ? `${app.sfx} (${SFX_BY_ID[app.sfx].idx})` : 'NULL (静音)';
  document.getElementById('teleMotion').textContent = app.motion;

  document.querySelectorAll('.scn-card').forEach(el => el.classList.toggle('active', el.dataset.id === app.activeScenarioId));
  document.querySelectorAll('.face-pick').forEach(el => el.classList.toggle('active', el.dataset.id === app.face));
  document.querySelectorAll('.sfx-pick').forEach(el => el.classList.toggle('active', el.dataset.id === app.sfx));
  refreshBackoffUI();
}

function switchTab(t) {
  app.tab = t;
  ['scn','face','sfx','chat'].forEach(k => {
    document.getElementById('tab_' + k).classList.toggle('active', k === t);
    document.getElementById('pane_' + k).classList.toggle('hidden', k !== t);
  });
}
function toggleMute() {
  app.muted = !app.muted;
  if (app.muted) stopAudio();
  document.getElementById('btnMute').textContent = app.muted ? '🔇 已静音' : '🔊 音效开';
}
function onVolChange(v) {
  app.volume = Number(v) / 100;
  document.getElementById('valVol').textContent = `${v}%`;
}
function downloadCurrentWav() {
  const sfx = SFX_BY_ID[app.sfx || 'SFX_WAKE'] || SFX_LIST[1];
  const { pcm, sampleRate: sr } = renderSfxPcm(sfx, app.volume);
  const buf = new ArrayBuffer(44 + pcm.byteLength);
  const dv = new DataView(buf);
  const wr = (o, s) => { for (let i = 0; i < s.length; i++) dv.setUint8(o + i, s.charCodeAt(i)); };
  wr(0,'RIFF'); dv.setUint32(4, 36 + pcm.byteLength, true); wr(8,'WAVE');
  wr(12,'fmt '); dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 1, true);
  dv.setUint32(24, sr, true); dv.setUint32(28, sr * 2, true); dv.setUint16(32, 2, true); dv.setUint16(34, 16, true);
  wr(36,'data'); dv.setUint32(40, pcm.byteLength, true);
  new Int16Array(buf, 44).set(pcm);
  const blob = new Blob([buf], { type: 'audio/wav' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `${sfx.id.toLowerCase()}_16k_v1_1.wav`;
  a.click();
  URL.revokeObjectURL(a.href);
}

function buildScenarioUI() {
  const cats = ['all', ...new Set(CRAB_ORCHESTRATION.scenarios.map(s => s.category))];
  const tabEl = document.getElementById('scnCatTabs');
  tabEl.innerHTML = '';
  cats.forEach(c => {
    const b = document.createElement('button');
    b.textContent = c === 'all' ? `全部 (${CRAB_ORCHESTRATION.scenarios.length})` : c;
    b.className = app.scnCat === c ? 'active' : '';
    b.onclick = () => { app.scnCat = c; buildScenarioUI(); };
    tabEl.appendChild(b);
  });

  const grid = document.getElementById('scnGrid');
  grid.innerHTML = '';
  CRAB_ORCHESTRATION.scenarios
    .filter(s => app.scnCat === 'all' || s.category === app.scnCat)
    .forEach(s => {
      const btn = document.createElement('button');
      btn.className = 'scn-card' + (app.activeScenarioId === s.id ? ' active' : '');
      btn.dataset.id = s.id;
      const pCls = s.priority === 'P0_SAFETY' ? 'red' : (s.priority.startsWith('P1') || s.priority.startsWith('P2') ? 'blue' : 'gray');
      btn.innerHTML = `
        <div class="scn-top">
          <span class="scn-title">${s.title}</span>
          <span class="pill ${pCls}">${s.priority}</span>
        </div>
        <div class="scn-tags">
          <span>${s.face_enum}</span> · <span>${s.sfx_enum || '静音'}</span> · <span>${s.motion_intent}</span>
        </div>
        <div class="scn-line">“${s.sample_line}”</div>
      `;
      btn.onclick = () => triggerScenario(s);
      grid.appendChild(btn);
    });
}

function buildFaceUI() {
  const cats = [
    ['all','全部 (30)'], ['voice','语音核心 (6)'], ['lively','可爱活泼 (6)'],
    ['calm','理性搭档 (6)'], ['mood','情绪陪伴 (6)'], ['new','新增趣味 (6)'],
  ];
  const tabEl = document.getElementById('faceCatTabs');
  tabEl.innerHTML = '';
  cats.forEach(([k, label]) => {
    const b = document.createElement('button');
    b.textContent = label;
    b.className = app.faceCat === k ? 'active' : '';
    b.onclick = () => { app.faceCat = k; buildFaceUI(); };
    tabEl.appendChild(b);
  });
  const grid = document.getElementById('faceGrid');
  grid.innerHTML = '';
  FACES.filter(f => app.faceCat === 'all' || f.cat === app.faceCat).forEach(f => {
    const btn = document.createElement('button');
    btn.className = 'mini-btn face-pick' + (app.face === f.id ? ' active' : '');
    btn.dataset.id = f.id;
    btn.innerHTML = `<span class="n">${f.cn}</span><span class="t">${f.id} · #${f.idx}</span>`;
    btn.onclick = () => {
      clearFlowTimers();
      const quick = (CRAB_ORCHESTRATION.remaining_expression_quick_map || []).find(q => q.face_enum === f.id);
      const matchScn = CRAB_ORCHESTRATION.scenarios.find(s => s.face_enum === f.id);
      applyState({
        priority: matchScn ? matchScn.priority : 'P3_EMOTION',
        face: f.id,
        sfx: quick ? quick.default_sfx : (matchScn ? matchScn.sfx_enum : null),
        motion: quick ? quick.motion_intent : (matchScn ? matchScn.motion_intent : 'ACT_IDLE_BREATHE'),
        line: matchScn ? matchScn.sample_line : (quick ? `${quick.use}（${f.id}）` : `单点预览定版表情：${f.cn}（${f.id}）`),
      });
    };
    grid.appendChild(btn);
  });
}

function buildSfxUI() {
  const grid = document.getElementById('sfxGrid');
  grid.innerHTML = '';
  SFX_LIST.forEach(s => {
    const btn = document.createElement('button');
    btn.className = 'mini-btn sfx-pick' + (app.sfx === s.id ? ' active' : '');
    btn.dataset.id = s.id;
    btn.innerHTML = `<span class="n">${s.cn}</span><span class="t">${s.id} · #${s.idx}</span>`;
    btn.onclick = () => {
      clearFlowTimers();
      applyState({
        priority: 'P3_EMOTION',
        face: s.face,
        sfx: s.id,
        motion: s.id === 'SFX_PARTY' ? 'ACT_CELEBRATE_CLAWS' : (s.id === 'SFX_WAKE' ? 'ACT_WAVE_RIGHT' : 'ACT_HAPPY_BOUNCE'),
        line: `正在试听同源 16kHz PCM 音效：${s.cn}（与 S3 固件 crab_sfx.h v1.1 逐样本同公式）`,
      });
    };
    grid.appendChild(btn);
  });
}

// Dialogue simulation tab
function appendChat(role, text, meta) {
  const log = document.getElementById('chatLog');
  const d = document.createElement('div');
  d.className = 'chat-msg ' + role;
  d.innerHTML = (meta ? `<span class="m">${meta}</span>` : '') + text;
  log.appendChild(d);
  log.scrollTop = log.scrollHeight;
}
function sendChat() {
  const inp = document.getElementById('chatInput');
  const txt = inp.value.trim();
  if (!txt) return;
  inp.value = '';
  appendChat('user', txt);

  const find = id => CRAB_ORCHESTRATION.scenarios.find(s => s.id === id);
  if (/急停|别动|停下|stop/i.test(txt)) {
    engageStopP0();
    appendChat('crab', '【P0 安全急停已锁定】立即静音并冻结动作意图。', 'P0_SAFETY · ACT_STOP_HOLD');
    return;
  }
  if (/勿扰|专注|别吵|心流/.test(txt)) {
    setPresenceMode('focus_dnd', true);
    appendChat('crab', '收到，已切入「心流·勿扰模式」，静音陪跑不打扰！', 'focus_dnd · FACE_FOCUS');
    return;
  }
  let target = find('SCN_08_HAPPY');
  let customDirect = null;
  if (/冷静|理性|分析|电路|电源|接线|风险/.test(txt)) target = find('SCN_13_RATIONAL_CALM');
  else if (/安全|短路|通电|警告/.test(txt)) target = find('SCN_15_SERIOUS');
  else if (/成功|通过|太爽|搞定|完成|庆祝/.test(txt)) target = find('SCN_12_PARTY');
  else if (/代码|搬砖|方案|学习|干活/.test(txt)) {
    customDirect = { priority: 'P5_IDLE', face: 'FACE_CODING', sfx: 'SFX_SURE', motion: 'ACT_NONE', line: '搬砖模式开启！我在旁边安静陪你敲代码/调方案，随时叫我。' };
  }
  else if (/委屈|电量|撒娇/.test(txt)) target = find('SCN_19_TEARY_SURPRISE');
  else if (/难过|卡住|呜呜|累|崩溃/.test(txt)) target = find('SCN_18_EMPATHY_COMFORT');
  else if (/尴尬|接错|翻车|汗/.test(txt)) {
    customDirect = { priority: 'P3_EMOTION', face: 'FACE_SWEAT', sfx: 'SFX_THINK', motion: 'ACT_NONE', line: '嘶…大汗滴下来了！没事，先断电再排查，硬件调试谁还没翻过小车～' };
  }
  else if (/可爱|喜欢|真棒|夸/.test(txt)) target = find('SCN_11_LOVE');
  else if (/确认|收到|没问题/.test(txt)) target = find('SCN_14_SURE');

  clearFlowTimers();
  applyState({ priority: 'P2_VOICE_IO', face: 'FACE_LISTEN', sfx: 'SFX_LISTEN', motion: 'ACT_CURIOUS_TILT', line: '正在聆听鲨鱼说话…' });
  app.flowTimers.push(setTimeout(() => {
    applyState({ priority: 'P2_VOICE_IO', face: 'FACE_THINK', sfx: 'SFX_THINK', motion: 'ACT_CURIOUS_TILT', line: '正在核对思路…' });
  }, 900));
  app.flowTimers.push(setTimeout(() => {
    if (customDirect) {
      applyState(customDirect);
      appendChat('crab', customDirect.line, `${customDirect.priority} · ${customDirect.face} · ${customDirect.sfx} · ${customDirect.motion}`);
    } else {
      triggerScenario(target);
      appendChat('crab', target.sample_line, `${target.priority} · ${target.face_enum} · ${target.sfx_enum || '静音'} · ${target.motion_intent}`);
    }
  }, 2000));
}
function quickChat(txt) {
  document.getElementById('chatInput').value = txt;
  sendChat();
}
document.getElementById('chatInput').addEventListener('keydown', e => { if (e.key === 'Enter') sendChat(); });

window.addEventListener('keydown', e => {
  if (document.activeElement === document.getElementById('chatInput')) return;
  if (e.code === 'Space') { e.preventDefault(); triggerBlink(false); }
});

// ==================== 9. MAIN ANIMATION LOOP ====================
function tick(now) {
  if (app.checkinDeadlineMs > 0) {
    const leftMs = app.checkinDeadlineMs - now;
    if (leftMs <= 0) {
      handleCheckinTimeout();
    } else {
      document.getElementById('countdownLabel').textContent = `轻敲门等待回应中：剩余 ${(leftMs / 1000).toFixed(1)} 秒…`;
      document.getElementById('countdownFill').style.width = `${Math.max(0, (leftMs / 10000) * 100)}%`;
    }
  }
  renderOledFrame(now);
  syncOledOutputs();
  render3D(now);
  requestAnimationFrame(tick);
}

// Init
initWebGL();
buildScenarioUI();
buildFaceUI();
buildSfxUI();
appendChat('crab', '嗨鲨鱼！这里把 3D 外观、30 套定版表情、16 套同源音效和 v1.1 人设防打扰规则全部串通了。输入一句话试试联动吧！', 'v1.0 就绪');
refreshUI();
requestAnimationFrame(tick);
</script>
</body>
</html>
"""

html_out = HTML_TEMPLATE.replace("__EMBEDDED_MESH_JSON__", mesh_str).replace("__EMBEDDED_ORCH_JSON__", orch_str)

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_out)

print(f"Generated: {OUT_HTML}")
print(f"File size: {os.path.getsize(OUT_HTML) / 1024:.1f} KB")
