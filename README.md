# Agent Skills 技能库

个人沉淀的可复用 AI Agent Skills 集合，覆盖代码驱动视频制作、动画规范与自动化工作流。

## 技能列表

| 技能名称 | 当前版本 | 核心能力简介 |
| :--- | :---: | :--- |
| [`video-clone-transfer`](./skills/video-clone-transfer/SKILL.md) | **v3.4** | 基于 Remotion 的 1:1 复刻、风格迁移与 60fps 代码驱动硬核科普/MV 制作流水线：融合双镜头（交互调试沙盒 × 无框 3B1B × Apple Motion）、三档手绘生长原语、两阶段配音省费工作流、`faster-whisper` 零漂移字级对齐、Freesound 真实 CC0 音效采源与暖纸 3D 纸艺封面规范。 |

## 目录结构

```text
agent-skills/
├── README.md
└── skills/
    └── video-clone-transfer/
        ├── SKILL.md                      # 技能主规范与触发规则（v3.4）
        ├── references/                   # 导演规范、锁定动效原语源码、定标片头/片尾模板
        │   ├── archetypes.md
        │   ├── cinematography_v2.md
        │   ├── manim_primitives.md
        │   ├── apple_ultimate_intro.md
        │   └── apple_ultimate_outro.md
        └── scripts/                      # 配音、Whisper 对齐、音效采源、抽帧验片等脚本
            ├── synth_voiceover.py
            ├── align_clauses_whisper.py
            ├── align_clauses_acoustic.py
            ├── sfx_source.py
            ├── extract_contact_sheet.py
            ├── build_compare_grid.py
            ├── gen_parchment_bg.py
            └── matte_sprites.py
```

## 快速使用

1. 将对应技能目录（如 `skills/video-clone-transfer/`）导入支持 Agent Skills 规范的 AI 助手或本地工作区。
2. 涉及付费配音合成时，通过环境变量注入密钥（例如 `export BREEZE_API_KEY=...`），仓库内不包含任何硬编码凭据。
