# Agent Skills 技能库

个人沉淀的可复用 AI Agent Skills 集合，覆盖代码驱动视频制作、极简视觉诗短片、本地 GPU 算力桥接与自动化工作流。

## 技能列表

| 技能名称 | 当前版本 | 核心能力简介 |
| :--- | :---: | :--- |
| [`video-clone-transfer`](./skills/video-clone-transfer/SKILL.md) | **v3.4** | 基于 Remotion 的 1:1 复刻、风格迁移与 60fps 代码驱动硬核科普/MV 制作流水线：融合双镜头（交互调试沙盒 × 无框 3B1B × Apple Motion）、三档手绘生长原语、两阶段配音省费工作流、`faster-whisper` 零漂移字级对齐、Freesound 真实 CC0 音效采源与暖纸 3D 纸艺封面规范。 |
| [`visual-poetry-shorts`](./skills/visual-poetry-shorts/SKILL.md) | **v2.0** | 面向抖音/小红书的 10–15 秒 3:4 竖屏（1080×1440, 30/60fps）极简视觉诗短视频工作流：提炼 5 条爆款基因，内置真 3D Blender Cycles 物理代码模板（16 段弹性花茎、顺风梳平、行波阵风积分、原生运动模糊）、48kHz 程序化配乐脚本与 7 项出片前强制真实感自检闭环。 |
| [`local-gpu-bridge`](./skills/local-gpu-bridge/SKILL.md) | **v1.0** | 通过零依赖、三层安全隔离的 Google Drive `inbox`/`outbox` 桥接协议连接本地 Windows/macOS 显卡（如 RTX 4060/4090），将 Blender Cycles OptiX 光追渲染与 FFmpeg 编码卸载至本机 GPU（20–40 倍提速），支持实时进度条与两阶段质检闭环。 |

## 目录结构

```text
agent-skills/
├── README.md
└── skills/
    ├── video-clone-transfer/
    │   ├── SKILL.md                      # 技能主规范与触发规则（v3.4）
    │   ├── references/                   # 导演规范、锁定动效原语源码、定标片头/片尾模板
    │   └── scripts/                      # 配音、Whisper 对齐、音效采源、抽帧验片等脚本
    ├── visual-poetry-shorts/
    │   ├── SKILL.md                      # 极简视觉诗短视频主规范（v2.0，含5条基因与7项自检）
    │   ├── references/                   # 视觉语法、动态钩子与真 3D Cycles 物理代码模板
    │   └── scripts/                      # 三幕式 48kHz 配乐合成与 12 帧接触表验片脚本
    └── local-gpu-bridge/
        ├── SKILL.md                      # 本地 GPU 桥接架构、任务协议与排错指南（v1.0）
        └── scripts/
            └── local_gpu_worker.py       # 零依赖安全监听 Worker（白名单 + 沙盒 + 口令 + 进度条）
```

## 快速使用

1. 将对应技能目录导入支持 Agent Skills 规范的 AI 助手或本地工作区。
2. 涉及付费配音合成或本地 GPU 桥接口令时，均通过运行时参数或环境变量传入，仓库内不包含任何硬编码凭据。
