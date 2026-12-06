# Agent Skills 技能库

个人沉淀的可复用 AI Agent Skills 集合，覆盖代码驱动视频制作、极简视觉诗短片、动画规范与自动化工作流。

## 技能列表

| 技能名称 | 当前版本 | 核心能力简介 |
| :--- | :---: | :--- |
| [`video-clone-transfer`](./skills/video-clone-transfer/SKILL.md) | **v3.4** | 基于 Remotion 的 1:1 复刻、风格迁移与 60fps 代码驱动硬核科普/MV 制作流水线：融合双镜头（交互调试沙盒 × 无框 3B1B × Apple Motion）、三档手绘生长原语、两阶段配音省费工作流、`faster-whisper` 零漂移字级对齐、Freesound 真实 CC0 音效采源与暖纸 3D 纸艺封面规范。 |
| [`visual-poetry-shorts`](./skills/visual-poetry-shorts/SKILL.md) | **v2.0** | 面向抖音/小红书的 10–15 秒 3:4 竖屏（1080×1440, 60fps）极简视觉诗短视频工作流：提炼「单一纯色底 × 单一强意象 × 空间文字物理交互（3D 遮挡/落花铺满/水波折射）× 三幕风势弧线」四条法则，内置无噪点 Blender 3.4 Cycles 3D 与 Python PIL/NumPy 2D 光学双引擎、48kHz 程序化拟音与柔音钢琴配乐脚本，以及 12 帧接触表验收闭环。 |

## 目录结构

```text
agent-skills/
├── README.md
└── skills/
    ├── video-clone-transfer/
    │   ├── SKILL.md                      # 技能主规范与触发规则（v3.4）
    │   ├── references/                   # 导演规范、锁定动效原语源码、定标片头/片尾模板
    │   │   ├── archetypes.md
    │   │   ├── cinematography_v2.md
    │   │   ├── manim_primitives.md
    │   │   ├── apple_ultimate_intro.md
    │   │   └── apple_ultimate_outro.md
    │   └── scripts/                      # 配音、Whisper 对齐、音效采源、抽帧验片等脚本
    │       ├── synth_voiceover.py
    │       ├── align_clauses_whisper.py
    │       ├── align_clauses_acoustic.py
    │       ├── sfx_source.py
    │       ├── extract_contact_sheet.py
    │       ├── build_compare_grid.py
    │       ├── gen_parchment_bg.py
    │       └── matte_sprites.py
    └── visual-poetry-shorts/
        ├── SKILL.md                      # 极简视觉诗短视频主规范（v2.0，沉淀5条爆款基因、真3D物理代码模板与7项自检红线）
        ├── references/                   # 四条视觉语法、配色/发布文案与双引擎规范
        │   ├── visual_grammar.md
        │   └── dual_engine_patterns.md
        └── scripts/                      # 三幕式 48kHz 配乐合成与 12 帧接触表验片脚本
            ├── synth_ambient_audio.py
            └── build_audit_sheet.py
```

## 快速使用

1. 将对应技能目录（如 `skills/video-clone-transfer/` 或 `skills/visual-poetry-shorts/`）导入支持 Agent Skills 规范的 AI 助手或本地工作区。
2. 涉及付费配音合成时，通过环境变量注入密钥（例如 `export BREEZE_API_KEY=...`），仓库内不包含任何硬编码凭据。
