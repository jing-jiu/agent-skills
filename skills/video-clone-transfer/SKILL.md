---
name: video-clone-transfer
description: Forensic 1:1 cloning, style transfer, and 60fps code-driven video production in Remotion for MVs, comparisons, and deep-dive architecture/source-code explainers (Anime PV, Continuous Morphing, 30fps Warm Paper-Editorial, and 60fps Dual-Lens Codex Sandbox × 3B1B × Apple Motion). Includes voiceover synthesis, acoustic pause tightening, 10ms speech-band cross-correlation sync, dual-lens Sandbox/3B1B directing, focus spotlighting, BGM/Foley mastering, and chunked 60fps rendering. Use whenever the user asks to clone or recreate a reference video/MV/explainer, apply a reference or paper-editorial/codex/3B1B/debugger-sandbox/Apple-Motion style to a new song or technical topic, build a deep-dive code/architecture explainer video, or sync voiceover, subtitles, and animations frame-accurately (复刻MV、复刻科普视频、1:1还原参考视频、参考视频风格迁移、纸媒风科普、达芬奇手稿风科普、3B1B源码科普、单步调试沙盒科普、苹果曲线动画科普、按样例视频节奏重构新视频).
---
# Video Clone & Style Transfer (MV + Deep Code-Driven Explainers)

Produce high-craft code-driven MVs, product comparisons, and deep-dive architecture/source-code explainers in Remotion by anchoring to either a reference video's forensic motion grammar or one of four proven built-in archetypes — with **10ms acoustic audio-subtitle-visual lockstep**, dual-lens Sandbox × 3B1B clarity, source-code accuracy, zero static dead-air, and reliable chunked 60fps rendering.

## When to Use

- The user uploads a reference MV or explainer video and asks for a 1:1 recreation or style transfer onto a new song, script, or topic.
- The user wants a code-driven video in one of the four built-in styles in `references/archetypes.md`:
  - **Archetype A**: 30fps Anime PV Card-Reveal & High-Energy Pop Cutout
  - **Archetype B**: 60fps Single-Stage Continuous Morphing (tech-comedy rap / kinetic typography)
  - **Archetype C**: 30fps Warm Paper-Editorial Explainer & 3D Paper-Craft Metaphor (~2 min comparisons / briefings)
  - **Archetype D**: 60fps Dual-Lens Codex Explainer (**Interactive Debugger Sandbox × Borderless 3B1B × Apple Motion**, 2–5 min source-code / algorithm / systems deep-dives)
- The user wants verifiable frame-by-frame visual craft and strict voice-subtitle-animation synchronization.

## Workflow

### Step 1: Forensic Reference Extraction (or Archetype Selection)

Never guess timing or layout from memory. When a reference video is supplied, inspect it with `ffprobe` and run `scripts/extract_contact_sheet.py` (`--fps 2.0` for `<= 45s` clips; `--fps 0.5` for `2–6 min` explainers) and inspect via `view_file`:

```bash
python3 scripts/extract_contact_sheet.py \
  --video /path/to/reference.mp4 \
  --start 0 --duration 15 --fps 2.0 \
  --out-dir work/ref_forensics \
  --audio-out public/audio/ref_slice.wav
```

If no reference video is supplied, select Archetype A, B, C, or D from `references/archetypes.md`.

### Step 2: Script, Dual-Lens Directing & Source-Code Accuracy Audit

- **Human-First Narration (Zero AI Buzzwords or Vague Metaphors)**: Write like a real senior engineer walking a colleague through a live debugger. Never hide real mechanisms behind vague metaphors (e.g., "一根线打过去"); state the real mechanism in plain spoken language.
- **Archetype D Dual-Lens Directing (`Sandbox ⇄ 3B1B`)**:
  - **Always open with a ~5s Astrolabe Title** (never jump straight into an IDE on frame 0), and anchor every act to **one consistent living UI component**.
  - Use **Interactive Debugger Sandbox** (3 panes: Step Debugger + Physical Heap/Cost Monitor + **Split `LIVE DOM` + `LIVE UI`** with Focus Spotlight dimming inactive panes to `0.58` and staggered code cross-morphs) for code execution, compile-output switches, and runtime cost proofs.
  - Dissolve smoothly (`sheetRange`) into **Borderless 3B1B Geometric Canvas** (`< 15` chars per anchor, zero text walls) for structural *why* (DOM trees, middle layers, linked lists, template cloning, event bubbling paths).
- **Mandatory Technical Accuracy Pre-Flight Audit**:
  - Never strawman the baseline (e.g., credit Vue 3's static hoisting / Block Tree instead of attributing Vue 2 full-tree diffing to Vue 3).
  - Verify every line of on-screen code (exact child indices like `child(n0, 1)` vs `firstChild`, reactive wrappers like `renderEffect`), distinguish compile-time switches from runtime cleanup, never invent micro-timings (`0.01ms`), and keep node counts 1:1 consistent across Heap, DOM Inspector, and 3B1B tree.
- **Never Fake Rhythm by Speeding Up Voiceover**: Keep narration at **exact `1.0x`**. Achieve snappiness via **60fps + Apple intent-split Bézier curves** (`appleEnter`, `appleMorph`, `appleSheet`) + SwiftUI springs (`stiffness: 380–420, damping: 30–32`).

### Step 3: Asset Preparation, Voiceover Mastering & 10ms Acoustic Alignment

**Track 1 — Anime PV Sprites (`scripts/matte_sprites.py`)**: Generate on solid `#FFFFFF` via `image_gen:generate_image`, then matte via border flood-fill.

**Track 2 — Parchment & Fonts (`scripts/gen_parchment_bg.py`)**: Generate `1280x720` warm parchment (`#efe6d6`), install `SmileySans-Oblique.otf` into `~/.local/share/fonts/` + `fc-cache -f`, and use warm-outlined floating subtitles (`4.2–4.5px #3c342d` stroke, transparent background, `#ffe08a` warm-gold keyword highlights in Archetype D; **NO dark pill boxes**).

**Track 3 — Audio-First Mastering (`scripts/synth_voiceover.py`) + 10ms Clause Lockstep (`scripts/align_clauses_acoustic.py`)**:
1. Normalize technical tokens for spoken naturalness before TTS (`Vue 3.6` → `Vue三点六`, `h()` → `h 函数`) while polishing display strings in subtitles. Cache dry per-chapter audio permanently (`--dry-dir`).
2. Run `scripts/synth_voiceover.py` for pause tightening (`1.0x`), BGM with voiceover sidechain ducking, and `-14 LUFS` mastering.
3. **Mandatory 10ms Acoustic Alignment (Single Source of Truth)**: Never use linear character-ratio timing estimates on pause-tightened audio (drifts 2–4s). Run `scripts/align_clauses_acoustic.py` (`300–3400Hz` speech-band envelope cross-correlation, `corr ~0.96–0.98`):

```bash
python3 scripts/align_clauses_acoustic.py \
  --beats-json beats.json \
  --timings-json public/audio/voiced_beats/timings.json \
  --dry-dir public/audio/voiced_beats \
  --master-wav public/audio/master.wav \
  --out-synced public/audio/voiced_beats/timings_synced.json \
  --out-clauses public/audio/voiced_beats/clauses_exact.json
```

Drive **subtitles (`40ms` lead-in)**, lens transitions, cursor steps, camera keyframes, visual reveals, and paper/brass Foley SFX from that single acoustic cue table.

### Step 4: Pre-Flight Sync Grid & Chunked Render / Mux

- **Mandatory 6–12 Frame Pre-Render Sync Grid**: Render `npx remotion still` frames across every act and lens transition (including opening title, Sandbox spotlight, 3B1B geometry, and final seal), stitch into a grid, and inspect via `view_file` to confirm 100% audio-subtitle-visual lockstep, zero edge clipping, and zero text overlap before full render.
- **Chunked 60fps Rendering**: On 2-core sandboxes, render `--concurrency=2 --codec=h264 --pixel-format=yuv420p --crf=18–19 --muted`. For 60fps videos `> 2 min` (`> 7,200` frames), split into `~5,000–7,000` frame chunks, concatenate via `ffmpeg -f concat -safe 0`, and mux audio with explicit stream mapping (`-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -movflags +faststart`). Verify via `ffprobe`.

### Step 5: Final Verification & Delivery

For 1:1 clones, verify side-by-side via `scripts/build_compare_grid.py`. For original explainers, verify the pre-render sync grid + `ffprobe` metadata before presenting the final MP4 via `google:show_file`.

## Gotchas

- **Architecture-diagram-wall fatigue ("看不懂")**: Don't stack text-heavy architecture boxes across 5 unrelated examples. Anchor to **1 living UI component**, pair **Sandbox (`LIVE DOM` + `LIVE UI` + Focus Spotlight)** with **Borderless 3B1B**, and open with a 5s title instead of dumping an IDE on frame 0.
- **Source-code inaccuracies & vague metaphors**: Audit every on-screen line of code (child indices, reactive wrappers), never strawman the baseline framework, never invent timings (`0.01ms`), and never use vague metaphors ("一根线") in place of real execution flow.
- **Camera edge clipping**: Cap `PerspectiveCameraRig` to `scale <= 1.07, x ∈ [-20, +20]` on 3-pane Sandbox layouts (and `<= 1.14, ±65` on wide 3B1B layouts) so panes never clip at frame edges or hit `CodexFolioHeader`.
- **Hard-cutting code on mode switches**: Never abruptly swap code lines via ternary `isVapor ? A : B`; stagger-fade old lines out and spring-slide new lines in while rolling counters smoothly.
- **Character-ratio drift & 60fps render timeouts**: Always align dry clauses against the mastered WAV via `scripts/align_clauses_acoustic.py` (10ms lockstep), keep narration at `1.0x`, and split 60fps renders `> 7,200` frames into chunks + `ffmpeg concat` + `-map 0:v:0 -map 1:a:0` audio mux.
- **Dark subtitle pill leak & robotic TTS fallback**: Never put dark pill boxes behind subtitles on warm parchment, and never use `rubberband=pitch=0.76` to fake a male voice from `gTTS`.

## Archetype D v2 升级铁律（电影级科普默认标准）
完整规范见 `references/cinematography_v2.md`，可复用描边组件见 `references/manim_primitives.md`：
- **标准片头**：统一采用 **Apple Keynote 极速动态排版 + 3D 景深穿行**（5.0–5.8s，巨字穿屏 → 3D 候选词星河 → 白闪光标出结果 → 标题定格），取代旧星盘片头。
- **短镜头与版式轮换**：单镜头严格控制在 **4–8 秒**（一镜一事，静音测试无静止死区），同屏主体 ≤ 3 组且至少留 1 个空象限，连续 3 镜不重复同一排版。
- **重点浅景深移焦（Rack Focus）**：讲到核心结论/痛点时，背景层施加 `filter: blur(10px) brightness(0.82)` 虚化退后，焦点卡片以 Apple 弹性曲线放大 `1.12×` 悬浮前景突出。
- **暖纸 × Manim 混血动效**：优先使用 `DrawRect`/`DrawPath` SVG 激光逐笔描边、`ValueTracker` 实时跳动累加器与底部常驻 `FormulaRail` 公式栏。
- **六条硬性剪辑红线**：未到拍严格 `opacity: 0`（禁止灰显剧透）；开镜 `≤ 0.3s` 出主视觉；镜尾保留 `≥ 0.7s` 保护带；遵守 Eye Trace 视线承接与 J-Cut 错峰；音效优先落句间气口并低于人声 ~12dB；交付前执行两遍线性 `loudnorm`（`-15 LUFS, 48kHz`）。

- **终极定标片头（v2.2）**：完整参数化模板见 `references/apple_ultimate_intro.md`（`AppleUltimate136Intro`，6.8s 纯浅色 1+3+6 合体：Don't Blink 浅色词暴 → Magic Move 1 → 零遮挡 3D 等轴测 5 层拆解 → Magic Move 2 → 带微图形 Apple Bento 封面），全面取代旧暗色/星盘片头。
- **原生 Z 轴聚焦与同步出字**：重点聚焦必须用原生元素 Z 轴拉近放大（严禁弹窗），所有文字配合 `RevealText`（320–480ms）与 SVG 描边同步；渲染统一 `--muted` + `ffmpeg` 混流避开 `::1:3000`。

- **两阶段配音省费铁律（v2.7）**：新视频必须先用免费机械语音（`edge-tts`/`gTTS`）+ `scripts/align_clauses_whisper.py`（`faster-whisper` 零漂移字级对齐）出完整初版供用户审阅画面与演算；**确认画面全部通过后**，再调用付费 Breeze `Codex架构师`（`voc_whfc5x7gd5ek`，`--no-tighten-pauses`）配正式音轨并重映射出终版。
- **v3.0 渐进构建与剪辑融合铁律（融合 `video-talkcraft`）**：严禁第 0 帧提前铺满整张静态图；所有图形/公式子项严格按 Whisper 字级时间戳逐句「说→显」增量画出来（未到拍 `opacity: 0`），配合 `DemoteGroup`（`demoteAt` 一拍一主角、说完即让位）与 `SlowCameraRig`（`1.00→1.025` 极缓推拉消定格感）；新风格首改必先出单幕有声样板确认。
- **v3.1 正文视觉统一红线**：严禁正文出现厚重纯黑块（`#1b1a18`）配霓虹字、严禁 `2.6px` 彩虹粗边框与系统 Emoji（`⚡⚠★`）；正文卡片统一复用 `EditorialCard`（`#fffdf8` 象牙白底 + `1.2px` 暖灰细边 + 柔和投影，严禁左侧彩色竖线），单屏最多 1 主色 + 1 辅色，与纯浅色 1+3+6 片头及终极片尾 100% 一体。
- **v3.2 布局安全框与 HUD 分层防越界铁律**：顶部章节 Header 与底部 `FormulaRail` 必须置于 `SlowCameraRig` **外部**保持静止（严禁随镜头缩放位移）；所有舞台内容严格锁定在居中 `1600px` 安全框内（`x ∈ [160, 1760]`、`y ∈ [130, 774]`），`SlowCameraRig` 缩放上限压低至 `1.00→1.025`；`FormulaRail` 必须按公式字数自适应宽与字号杜绝文字撑破边框；上下堆叠模块间强制留白 `>= 36px`。
- **v3.3 纸上手绘三档画速与细节精修铁律**：① **三档画速对比（`pace="fast" | "normal" | "hero"`）**：小号英文角标/分割线/标尺刻度/高频小格走快笔（`240–380ms`，无笔尖点），普通卡片与结论句走中速（`480–640ms`），章标题/3D核心轮廓/底部公式/红线痛点走慢笔仪式感（`860–1180ms`，SVG 逐字矢量描边灌墨 + 钢笔绕框与实时笔尖点），核心图表（3D立方体、柱状图、标尺）统一“先勾线框再灌色”；② **严禁带点零等宽字体**：数字/KPI/公式一律使用 `'Inter', 'Noto Sans CJK SC', 'DejaVu Sans', sans-serif`（杜绝 Linux 回退到带中心圆点的 `DejaVu Sans Mono`）；③ **卡片禁左侧竖线**：`EditorialCard` 保持纯象牙白微边框 + 轻投影；④ **SVG 基线补偿与开场对称留白**：计算垂直间距须按字高 `0.85×fontSize` 扣除基线上沿，章节开场固定视觉居中 `y=500`、三行真实字边缘间距对称 `>= 28px`；⑤ **数据流与标尺动效规范**：硬件通道/数据搬运必须用多包错峰（≥3 组）+ 方向箭头 + 两端正弦渐显渐隐（严禁单胶囊 `% 1` 硬跳帧），未知长度示意用带刻度建筑标尺替代往复振荡进度条。
- **v3.4 动效参数模板锁与高点击率纸艺封面规范**：`references/manim_primitives.md` 已锁定全套 60fps Apple 贝塞尔曲线（`appleEnter`/`appleMorph`/`appleSheet`）、三档弹簧、三档 `DrawPace` 笔迹 `RevealText`、带笔尖 `EditorialCard`、`BeatGroup`、`SlowCameraRig` 与自适应 `FormulaRail` 完整源码；发布封面采用 `references/cinematography_v2.md` 中的**暖纸 3D 纸艺解剖室风格**（左上深绿笔刷+手撕集数标、左两行红绿冲突大字、右单主体 3D 纸艺奇观），并用 `ffmpeg` 无损写入 MP4 `attached_pic` 内嵌封面轨（不改动原 6.8s 片头动画）。
