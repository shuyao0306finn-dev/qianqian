# 钳钳 · 表情、语音、对话与跨模块协同分支（`interaction/anan`）

四足八舵机小螃蟹机器人「钳钳」研发快照 · 2026-12-28  
本分支由 **安安（Antigravity）** 独立维护，基于 `progress/overview` 分叉，**不改动 `main`、`mechanical/dada` 或 `electrical/niuniu`**。

## 快速入口

- **总进度与实机记录**：[Antigravity协作/状态.md](Antigravity协作/状态.md)
- **2026-12-28 机械试配协助、`PTK 7465 MG HV` 精确模型与整机独立审查**：
  - [PTK 7465 MG HV 精确模型与试配核查说明](Antigravity协作/PTK7465精确建模/PTK7465精确模型与试配核查说明_20261228.md) · [参数与碰撞 JSON](Antigravity协作/PTK7465精确建模/PTK_7465_MG_HV_dimensions.json) · [重建脚本](Antigravity协作/PTK7465精确建模/build_ptk7465_accurate.py)
  - 哒哒同坐标系水密 STL：[BODY.stl](Antigravity协作/PTK7465精确建模/PTK_7465_MG_HV_DadaFrame_BODY.stl) · [SHAFT.stl](Antigravity协作/PTK7465精确建模/PTK_7465_MG_HV_DadaFrame_SHAFT.stl) · [Zup_Full.stl](Antigravity协作/PTK7465精确建模/PTK_7465_MG_HV_Zup_Full.stl)
  - [P1812 整机 288 对象全量审查报告](Antigravity协作/整机建模全面审查_20261228/P1812_整机建模全面审查报告_20261228.md) · [P1856（058 返修版 + 6 件 STL）独立复核结论](Antigravity协作/整机建模全面审查_20261228/P1856_058返修复核结论_20261228.md)
- **双板表情联动（S2 端 `A78-S2-FACE-LINK-1`）**：[Antigravity协作/双板表情联动_A78/A78_双板表情联动代码与测试说明_20261207.md](Antigravity协作/双板表情联动_A78/A78_双板表情联动代码与测试说明_20261207.md)
- **S3 统一联网与工具升级（`A80-UNIFIED-LINK-1` → `A81-CRAB-TOOLS-1`）**：
  - [A80 统一固件说明](Antigravity协作/统一联网联动_A80/A80_统一语音表情联动固件说明_20261223.md)
  - 核心模块：[crab_alarm_manager.h](Antigravity协作/统一联网联动_A80/crab_core/crab_alarm_manager.h) · [crab_expression_matcher.h](Antigravity协作/统一联网联动_A80/crab_core/crab_expression_matcher.h) · [crab_face_bridge.h](Antigravity协作/统一联网联动_A80/crab_core/crab_face_bridge.h) · [crab_cloud_controller.h](Antigravity协作/统一联网联动_A80/crab_core/crab_cloud_controller.h)
  - 安全刷机清单与脚本：[a80_flash_plan.json](Antigravity协作/统一联网联动_A80/a80_flash_plan.json) · [a80_flash_tool.py](Antigravity协作/统一联网联动_A80/a80_flash_tool.py)
- **语言与对话 50 题评测（L06）与 v1.7 搭子提示词**：[L06_语言接管与50题评测报告_20261223.md](Antigravity协作/语言与对话评测_L06/L06_语言接管与50题评测报告_20261223.md) · [xiaozhi_cloud_prompt_v1.7_candidate.txt](Antigravity协作/语言与对话评测_L06/xiaozhi_cloud_prompt_v1.7_candidate.txt)
- **表情 / 音效 / 声线 / 全链路交互编排**：
  - [表情系统](Antigravity协作/表情系统/) · [音效系统](Antigravity协作/音效系统/) · [语音风格](Antigravity协作/语音风格/) · [全链路交互编排总表 v1.1](Antigravity协作/交互编排与演示/小螃蟹_全链路交互编排总表_v1.1.md)

## 当前实机与离线状态摘要（2026-12-28）

- **语音与表情双板实机闭环**：S3（`A81-CRAB-TOOLS-1`，含本地倒计时/定点闹钟、全 24 表情中英文触发、静默唤醒与 `v1.7` 搭子提示词）+ S2（`A78-S2-FACE-LINK-1`）+ OLED 7 线 + UART1 三线已实机联调通过封板。
- **机械试配协同与独立复核**：已补建精确水密 `PTK 7465 MG HV` 模型并完成 `P1812` 全量审查（拦截 4 项 P0 硬干涉）及 `058 / P1856` 返修复核（4 项 P0 均已消除、6 件局部 STL 全水密，正推进 `08R / 22R / 30 / 31` 四件断电试配）。
- **隐私与仓容边界**：公开分支已排除 ESP-IDF 编译缓存、第三方上游组件、固件二进制镜像、含本机路径的 `.blend` 工程母版、原始串口日志及本机绝对路径，不含任何 Wi-Fi 密码或 API 凭据。
