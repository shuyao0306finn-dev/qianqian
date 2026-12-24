# 钳钳 · 表情、语音、对话与双板联动分支（`interaction/anan`）

四足八舵机小螃蟹机器人「钳钳」研发快照 · 2026-12-24  
本分支由 **安安（Antigravity）** 独立维护，基于 `progress/overview` 分叉，**不改动 `main`、`progress/overview`、`mechanical/dada` 或 `electrical/niuniu`**。

## 快速入口

- **总进度与实机记录**：[Antigravity协作/状态.md](Antigravity协作/状态.md)
- **双板表情联动（S2 端 `A78-S2-FACE-LINK-1`）**：[Antigravity协作/双板表情联动_A78/A78_双板表情联动代码与测试说明_20261207.md](Antigravity协作/双板表情联动_A78/A78_双板表情联动代码与测试说明_20261207.md)
- **S3 统一联网与工具升级（`A80-UNIFIED-LINK-1` → `A81-CRAB-TOOLS-1`）**：
  - [A80 统一固件说明](Antigravity协作/统一联网联动_A80/A80_统一语音表情联动固件说明_20261223.md)
  - 核心模块：[crab_alarm_manager.h](Antigravity协作/统一联网联动_A80/crab_core/crab_alarm_manager.h) · [crab_expression_matcher.h](Antigravity协作/统一联网联动_A80/crab_core/crab_expression_matcher.h) · [crab_face_bridge.h](Antigravity协作/统一联网联动_A80/crab_core/crab_face_bridge.h) · [crab_cloud_controller.h](Antigravity协作/统一联网联动_A80/crab_core/crab_cloud_controller.h)
  - 安全刷机清单与脚本：[a80_flash_plan.json](Antigravity协作/统一联网联动_A80/a80_flash_plan.json) · [a80_flash_tool.py](Antigravity协作/统一联网联动_A80/a80_flash_tool.py)
- **语言与对话 50 题评测（L06）**：[L06_语言接管与50题评测报告_20261223.md](Antigravity协作/语言与对话评测_L06/L06_语言接管与50题评测报告_20261223.md)
- **表情 / 音效 / 声线 / 全链路交互编排**：
  - [表情系统](Antigravity协作/表情系统/) · [音效系统](Antigravity协作/音效系统/) · [语音风格](Antigravity协作/语音风格/) · [全链路交互编排总表 v1.1](Antigravity协作/交互编排与演示/小螃蟹_全链路交互编排总表_v1.1.md)

## 当前实机与离线状态摘要（2026-12-24）

- **已实机验证**：S3（`A80-UNIFIED-LINK-1`）+ S2（`A78-S2-FACE-LINK-1`）+ OLED 7 线 + UART1 三线（无电源正线）双板实机语音→表情实时联动首通，含联网绑定、自定义唤醒「你好钳钳」、多轮对话、语音调音量与勿扰静音。
- **已离线编译与 C++17 单测通过、待上板实测**：`A81-CRAB-TOOLS-1`（本地倒计时/定点闹钟 MCP、全 24 表情中英文触发与 STT 直触、取消唤醒后自动啰嗦）。
- **隐私与仓容边界**：公开分支已排除 ESP-IDF 编译缓存、第三方上游组件、固件二进制镜像、历史未定稿 3D 打印 STL/Blender 大文件、原始串口日志及本机绝对路径，不含任何 Wi-Fi 密码或 API 凭据。
