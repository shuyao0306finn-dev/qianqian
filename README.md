# 钳钳

四足八舵机小螃蟹机器人 · 研发快照 · 2026-12-24

| 分支 | 内容 |
| --- | --- |
| [progress/overview](https://github.com/shuyao0306finn-dev/qianqian/tree/progress/overview) | 合并浏览 |
| [mechanical/dada](https://github.com/shuyao0306finn-dev/qianqian/tree/mechanical/dada) | 哒哒 · 结构、动作及验证 |
| [electrical/niuniu](https://github.com/shuyao0306finn-dev/qianqian/tree/electrical/niuniu) | 牛牛 · 电源、布线及验证 |
| [interaction/anan](https://github.com/shuyao0306finn-dev/qianqian/tree/interaction/anan) | 安安 · 表情、语音、对话与双板联动 |

## 从这里开始

- [机械进度](机械设计/哒哒/状态.md) · [P1388 双前钳换脚](机械设计/哒哒/协作79_PTK7465可行性/P1388_双前钳换脚复核.md)
- [电气进度](电气设计/牛牛/状态.md) · [P1185 电气补核](电气设计/牛牛/P1185_电气补核.md)
- [交互与双板进度](Antigravity协作/状态.md) · [A80/A81 统一语音表情联动](Antigravity协作/统一联网联动_A80/A80_统一语音表情联动固件说明_20261223.md) · [L06 50 题评测](Antigravity协作/语言与对话评测_L06/L06_语言接管与50题评测报告_20261223.md)

当前仅为离线工程记录。换脚抽检各工况采用不同时序，未完成统一轨迹验证。四膝供电、温升与实物承载仍待实测。历史接线、模型和打印件可能已废弃，请勿据此直接采购、上电或打印。

公开快照排除运行环境、浏览器数据、缓存、商家原图及手册。脚本保留研究过程，部分本机路径已替换，其他角色目录和外部依赖未附带。

## 下载与回退

当前设计可从 [P1304 支架试排](机械设计/哒哒/协作79_PTK7465可行性/P1304_输入与可拆支架试排.blend) 与 [P1314 开盖末姿](机械设计/哒哒/协作79_PTK7465可行性/P1314_开盖让位末姿_非打印.blend) 开始检查。P1388 为后续计算报告。P01 为早期建模记录。

[历史文件索引](历史文件索引.tsv) 按路径列出 1,523 件历史文件。查到包名后到 [历史归档](https://github.com/shuyao0306finn-dev/qianqian/releases/tag/history-20261224) 下载相应 ZIP，各包独立解压。可用 [SHA256SUMS](SHA256SUMS) 校验。仓库默认下载不含这些附件。

| 文件名前缀 | 内容 |
| --- | --- |
| cad | 212 个 STEP、20 个 STL，含已废弃、未通过及禁止打印的模型 |
| frames | 1,077 张动作过程帧 |
| blender、legacy、stages | 214 个历史 Blender 工程。部分模型清除了本机用户名并重新压缩，原始记录中的哈希可能不再匹配 |

历史记录中引用的厂家文件、个人电脑路径和外部工程可能不可用。旧 Rhino 方案含本机信息，仅保留在本地。文件完整性校验不包含逐个打开模型或复现实验。
