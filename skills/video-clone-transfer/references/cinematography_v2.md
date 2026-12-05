# Archetype D v2 — 电影级科普导演与剪辑规范（Plan B 混血标准）

本规范融合 **Apple Keynote 电影感片头**、**Warm Paper-Editorial 双镜头底色**、**Manim 激光逐笔描边** 与 **专业影视剪辑六大铁律**，作为 `video-clone-transfer` 制作硬核科普视频的默认导演标准。

## 1. 标准片头模板（Standard Opening · 5.0–5.8s）
- **锁定方案 2（Apple Keynote 极速动态排版 + 3D 景深穿行）**，淘汰旧式静态星盘片头：
  1. **Beat 1 (0.0–1.1s)**：先抛逻辑起点——黑底大字打字机敲出核心输入/问题（如 `「中国的首都是」`），让观众 1 秒理解因果上下文。
  2. **Beat 2 (1.0–2.3s)**：3D 候选词/节点星河景深飞掠 + 空间 Whoosh 音效。
  3. **Beat 3 (2.3–3.2s)**：高对比浅色闪切，核心结果（如 `「北京」`）伴随光标一闪弹出。
  4. **Beat 4 (3.2–5.5s)**：Whip-zoom 回拉定格主标题与副标题，最后 0.5s 丝滑溶入暖羊皮纸正片第一镜。

## 2. 暖纸 × Manim 混血动效原语（Plan B）
- **SVG 激光逐笔描边（`DrawRect` / `DrawPath`）**：卡片边框、流程箭头、坐标轴优先使用 `pathLength={1000}` + `strokeDashoffset` 逐笔“画出来”，替代僵硬的 `opacity` 淡入。
- **实时跳动累加器（ValueTracker）**：涉及累计概率、分数阈值、内存增长时，必须配置实时跳动的大号等宽数字计数器，跨过阈值瞬间触发视觉事件（如红虚线截断）。
- **底部常驻公式栏（`FormulaRail`）**：贯穿全片底部安全区（字幕上方或一体化排版），同步左到右“写出”当前步骤的核心数学公式与大白话注释。

## 3. 重点时刻：浅景深移焦（Rack Focus / Background Blur）
- 当配音念到核心结论、致命坑点或决定性一步时，不再仅靠把非焦点面板调暗到 `0.58`：
  - **背景层**：320–400ms 内平滑施加 `filter: blur(9px~12px) brightness(0.82)` 虚化退后；
  - **焦点主角层**：跳过模糊，以 Apple 弹性曲线放大至 `1.08×~1.15×` 悬浮到前景中心并配立体投影；
  - 重点讲完后丝滑退焦还原，保留完整空间上下文。

## 4. 专业剪辑六大铁律（炼化自 `video-talkcraft` + Walter Murch Rule of Six + Remotion Best Practices）
1. **短镜头法则（4–8 秒/镜，Pattern Interrupt）**：严禁单构图硬撑 20–30 秒。长知识点必须拆为多个 4–8 秒的短镜头，一镜一事；用静音测试（Mute Test）检查，连续 >5 秒无实质视觉演进即必须切镜。
2. **未到拍不显形 & 开镜不空台**：配音词锚未到的卡片/数字严格 `opacity: 0`（严禁灰显提前剧透）；但切镜后 `≤ 0.3s` 内必须有主视觉入场，绝不空画布干等。
3. **镜尾保护带（≥ 0.7s）**：任何重要动效落位距当前镜头出点至少留 `0.7s` 阅读呼吸时间，防止被转场吞掉。
4. **同屏预算 ≤ 3 组 + 至少留 1 个空象限 + 版式轮换**：同一时刻同屏主体不超过 3 组，至少留 1/4 空白；连续 3 个镜头严禁重复同一种排版（强制在全景 / 双栏 / 柱状图 / 局部特写 / 流程图之间轮换）。
5. **眼动追踪（Eye Trace）与 J-Cut 音画错峰**：上一镜结尾的视觉焦点位置，作为下一镜新主角的入场承接区，视线零跳跃；切镜时下句配音或转场音效可比画面提前 `0.12–0.18s` 进入。
6. **双遍 Loudnorm（`-15 LUFS, 48kHz`）+ 确定性首镜预览**：关键音效电平低于人声 ~12dB 且优先落在句间气口；成片交付前统一走两遍线性响度归一；长片渲染前必先出 1 分钟内或单镜有声样板确认，代码全程零 `Math.random()`。

## 5. 实战复盘新增三条精修细则（v2.1）
- **片头因果闭环**：禁止片头凭空蹦出孤立数字（如没上下文就出 `4,096 维`）。必须遵循「输入问题（打字机）→ 3D 后台候选星河穿行 → 锁定答案 → 标题定格」的因果顺序。
- **文字与图形同频动态出字（`RevealText`）**：所有新进场标题、卡片正文与公式均须配合打字机（`mode="type"`）或轻柔滑入（`mode="wipe"`）动态出现，严禁“框在描边、字却啪一下全出现”；单条出字时长严格控制在 **320–500ms**，与 SVG 描边同步完成，绝不拖沓。
- **原生元素 Z 轴冲镜聚焦（Native Z-Axis Rack Focus，严禁另弹弹窗！）**：讲到重点时，绝不在虚化背景上额外弹出一个割裂的新弹窗，而是将**画面中原本就存在的那个主角元素本身**（如「北京 +12.5」那一行、柱状图里「北京 62%」那根柱子、显存里「Slot 4」那条槽位）单独置于前景清晰层，沿 Z 轴平滑放大 `1.18×–1.28×` 并向镜头中心微移+立体投影，同时其余背景元素 `blur(10px) brightness(0.78) scale(0.96)` 退后虚化，讲完再原路退回。

## 6. 实战踩坑全复盘与红线清单（v2.2 终版定标）
以下坑点均在实战中真实复现并解决，后续所有硬核科普制作必须严格遵守：
1. **严禁暗色调开场与割裂分段**：正片为暖羊皮纸浅色系时，片头严禁使用纯黑/暗色调棚拍或生硬三段拼凑；必须使用 **纯浅色暖白/暖纸基调的 `AppleUltimate136Intro`（1+3+6 合体：Don't Blink 浅色词暴 → Magic Move 1 收缩变形 → 3D 等轴测五层零遮挡爆炸图 → Magic Move 2 放平 → Apple Bento 便当盒微图形封面）**，全程 6.8s 一气呵成。
2. **3D 等轴测叠层严防上下压字**：倾斜卡片 `height` 与垂直间距 `pitch` 必须满足 `pitch >= height * 1.18`（如 `height=136px, pitch=164px`），并加 `borderBottom: 8px solid <color>` 表现真实芯片厚度，确保 5 层文字 100% 露出零遮挡。
3. **文字必须与 SVG 描边同频动态出现**：严禁框线在描边、文字却“啪”一下全出现。统一使用 `RevealText`（320–480ms 打字机/轻柔滑入）与 `DrawRect`/`DrawPath` 同步完成，不拖沓。
4. **重点聚焦严禁“另弹弹窗”，必须做原生元素 Z 轴冲镜（Native Z-Axis Rack Focus）**：讲到重点时，绝不在虚化背景上额外弹出一个新弹窗框；而是将**画面中原本就存在的那个主角元素本身**抽离到前景清晰层，沿 Z 轴平滑放大 `1.22×–1.34×` 并微移向视觉中心+立体投影，其余背景施加 `filter: blur(10px) brightness(0.78) scale(0.96)` 虚化后退。
5. **Bento 卡片忌纯文字单薄**：每张 Bento 数据卡右上角需配一枚极简语义 SVG 微图形（打分柱 / 环形进度 / 叠片 / 显存格），提升苹果官网级精致度。
6. **Remotion 沙盒渲染端口避坑**：沙盒内直接渲染带 `<Audio>` 时偶发 `connect ECONNREFUSED ::1:3000`。**统一采用 `--muted` 渲染纯视频（长片按 ~4,800 帧分块）+ `ffmpeg` 无损拼接并混流母带 WAV（`-c:v copy -c:a aac -b:a 192k -movflags +faststart`）**，100% 稳定且更快。
7. **字幕字段类型严格对齐 `SubEntry`**：`CodexSubtitle` 要求 `{ start, end, chapter, zh }`，严禁误写成 `startSec/endSec` 导致静帧无字幕；渲染前必过 `npx tsc --noEmit` 与 6–12 帧审片网格检查。
8. **双遍线性 Loudnorm 与技能包文件规范**：交付音轨统一走两遍线性 `loudnorm`（`I=-15:TP=-1.5:LRA=11`, `-ar 48000`）；向技能包写入可复用 TSX 模板时，必须包裹为 `.md` 文档（禁止裸放 `.tsx` 导致 `ZIP_DISALLOWED_MIME_TYPE`）。

---

## v2.3 Mechanism-First Step-by-Step Demonstration Rule (拒绝“一句话带过”)

**Iron Law**: Whenever the voiceover mentions a concrete mathematical operation, algorithmic transformation, or cross-module data flow (e.g., Dot Product, Softmax $e^z$ & normalization, Temperature `z / T`, Top-K / Top-P renormalization, Autoregressive token feedback, Causal Mask invariance, KV Cache read rays, Vue Proxy trap / Dep tracking / Vapor direct DOM bind), **you MUST physically animate the step-by-step calculation or data path on screen — NEVER summarize it with a static conclusion card or a single line of text.**

Mandatory checklist per act before rendering:
1. **Arithmetic / Vector Operations** (e.g., Dot Product, Weighted Sum, `z / T`): Show live element-wise multiplication/division rows + accumulator bar AND (when geometric) a 2D vector angle compass showing why aligned vectors yield positive scores and opposing vectors yield negative scores.
2. **Non-Linear / Distribution Functions** (e.g., Softmax $e^z$, ReLU/SwiGLU, Top-P renormalization): Plot the actual transformation curve (e.g., $y=e^z$ lifting negative logits above 0), display the explicit denominator collector ($\Sigma$), and physically animate bar heights rescaling during renormalization ($\div 0.92 \to 100\%$).
3. **Matrix / Masking Proofs** (e.g., Causal Mask, Self-Attention): Draw the actual $N\times N$ matrix grid with lower-triangle `✓` and upper-triangle `-∞` cells instead of writing prose explaining why past tokens don't see future tokens.
4. **State Loops & Memory Reads** (e.g., Autoregressive loop, KV Cache Decode, Reactive trigger): Physically animate the token/signal chip gliding along the return track, layer-by-layer scanner pulse inside the engine block, and animated cross-module query rays (`Q₄·Kᵀ`) hitting specific VRAM/memory slots.
5. **Zero Dead Air**: Audit every spoken clause against the visual timeline; no 5+ second stretch may remain static while the narrator introduces a new concept (e.g., Top-K vs Top-P must each have their own live visual state).

---

## v2.4 Automated 1fps Main-Canvas Dead-Air Gate (逐秒主画布静止检测)

Before delivering ANY full rendered video, run an automated 1fps pixel-difference audit on the rendered MP4 (masking out the bottom subtitle/progress band `y >= 870px` on 1080p) and cross-reference against spoken clauses:
- **Threshold**: Mean pixel difference `< 0.08` across `>= 4` consecutive seconds during active narration triggers a **DEAD-AIR FAIL** (only the final 3–4s outro hold is exempt).
- **Fix**: Never leave a canvas half-empty or frozen while narration introduces new concepts (e.g., add flying token chips, pulsing callouts, live O(N²) curves, sequential Q/K/V pill highlights, or slider push-throughs to `T=2.5` hallucination warnings).

---

## v2.5 Strict Z-Axis Focus Release Rule (聚焦即说即收，严禁拖尾挡新元素)

1. **Pre-Release Before Next Cue**: Every Native Z-Axis Rack Focus MUST complete its release (`focus → 0`, background `blur(0px)`) **at least 0.35s BEFORE the next spoken clause or next new visual element enters**. NEVER draw a new card/bar/callout inside a blurred (`blur(10px)`) background while the previous focus element is still hogging the foreground.
2. **Duration Cap**: Unless the focused element is the closing beat of the entire shot/act, cap a single Z-axis focus hold to **2.5s–3.8s max**. For back-to-back key points, immediately restore crisp focus (or cleanly hand off highlight) the instant the first point's clause ends.

---

## Default Archetype D v2 Voiceover Timbre (Breeze TTS)
- **Voice Name**: `Codex架构师 (Archetype D v2)`
- **Breeze `voice_id`**: `voc_whfc5x7gd5ek` (`model_id: breeze-tts-2`, `language_code: zh`, pass API key via `BREEZE_API_KEY` env var; do NOT send deprecated `speed`/`guidance_scale` top-level fields).

---

## v2.5 Universal Outro & Natural-Cadence DP Alignment
- **Standard Outro**: Append `CodexUltimateOutro` (`references/apple_ultimate_outro.md`, 7.0s @ 60fps + resolving Rhodes chord) to every Archetype D explainer.
- **Natural Cadence for Breeze (`Codex架构师`)**: Always pass `--no-tighten-pauses --gap 0.45` when mastering `Codex架构师` (`voc_whfc5x7gd5ek`) dry tracks so natural breathing pauses are preserved instead of rushed.
- **DP Character-Weighted Acoustic Alignment**: Use dynamic programming over spoken character weights + real silence valleys (`>= 80ms`) on the zero-BGM dry track to guarantee 0.00s drift across all clauses.

---

## v2.6 Mandatory Whisper ASR Word-Level Alignment (`scripts/align_clauses_whisper.py`)
- **NEVER rely on energy-only pause heuristics for Chinese narration**: Breath pauses inside long clauses or short commas can cause 1.5–2.8s subtitle/animation drift.
- **Standard Aligner**: Always run `scripts/align_clauses_whisper.py` (`faster-whisper`, `base`, CPU `int8`, `word_timestamps=True`) on the cached zero-BGM dry chapter MP3/WAVs to lock every punctuation-split script clause to its TRUE recognized spoken character timestamp (`0.00s` drift, zero extra TTS cost).

---

## v2.7 Two-Stage TTS Cost-Saving Gate (先免费机械音验收画面，定稿后再换 Breeze 正式配音)
**MANDATORY WORKFLOW FOR ALL NEW VIDEOS**:
1. **Stage 1 — Free Draft Voiceover (`edge-tts` / `gTTS`)**: Always generate the first full draft video using **free local/mechanical TTS** (`--provider edge` with `gTTS` fallback, zero API credits spent) + `scripts/align_clauses_whisper.py` (`faster-whisper` word-level lockstep). Deliver the complete 60fps draft video for the user to review visuals, step-by-step mechanisms, dead-air, and Z-axis focus release.
2. **Stage 2 — Paid Breeze Final Mastering (`Codex架构师` · `voc_whfc5x7gd5ek`)**: **ONLY AFTER the user explicitly approves the Stage 1 draft video**, synthesize the final voiceover with Breeze TTS (`--provider breeze --voice voc_whfc5x7gd5ek --no-tighten-pauses --gap 0.45`), re-run `scripts/align_clauses_whisper.py` for 0.00s Whisper ASR lockstep, warp act frames via `actWarp.ts`, and render the final mastered MP4. Never burn paid Breeze TTS credits on unreviewed first drafts!

---

## v3.0 Progressive Build-On, G3 DemoteAt & G1 SlowCameraRig (融合 `video-talkcraft` 剪辑铁律)

Root-cause fix for "画面一开始就画死了，人说话时只能干等":
1. **Strict Zero-Spoiler Progressive Build-On (未到拍严格 `opacity: 0`)**:
   - NEVER render a complete diagram, matrix, or multi-card stage unconditionally at `t = 0` (`raw <rect>` / `<text>` count at `t = 0` must be `<= 3`).
   - Every visual sub-unit (node, pipe, matrix block, formula term, badge) MUST be gated by its exact Whisper ASR clause timestamp via `RevealGroup(startSec)` / `DrawRect(startSec)` / `RevealText(startSec)` so **the build order IS the teaching** (Mayer Temporal Contiguity Principle).
2. **G3 Demote State Machine (`demoteAt` = next hero's spoken cue)**:
   - One beat, one visual hero. When the narrator finishes element A and introduces element B at `t_B`, wrap element A in `DemoteGroup(demoteSec={t_B}, demotedOpacity={0.42})` so element A gracefully recedes without disappearing or cluttering — guiding the viewer's eye cleanly to B without needing full-screen blur every time.
3. **G1 SlowCameraRig (`scale: 1.00 -> 1.025`)**:
   - Wrap every independent shot in a gentle, single-direction scale drift (`1.00 -> 1.025` or `1.025 -> 1.00`, no jitter, no rotation) so even during 2–3s comprehension holds the frame feels alive like cinema rather than a frozen slide.
4. **No Box-in-Box Dashboard Walls**:
   - Place diagrams directly on the warm parchment canvas with generous whitespace and thin architectural hairlines; reserve solid dark/colored fills for genuine heroes and live data packets.
5. **Pre-Render Premature-Reveal Audit**:
   - Before rendering, verify via script that every core diagram component is gated by its Whisper timestamp (`clauses_exact.json`) and test a 60s single-act voiced sample before full-episode rendering.

---

## v3.1 Unified Body Design-System Lock (正文视觉与 Apple 片头/片尾 100% 统一红线)

To prevent body scenes from clashing with the pure-light Apple 1+3+6 Intro and Editorial Outro:
1. **NO Heavy Black Slabs (`#1b1a18` / `#1f1d1a`) in Body Scenes**: Never drop pitch-black rectangles with neon green/pink text onto warm parchment (when demoted they turn muddy gray). Use warm ivory `#fffdf8`, tinted alabaster (`#f5efe3` / `#eaf5f1` / `#fbf1ec`), or restrained deep forest slate (`#1e3a34`) for micro pills only.
2. **Unified `EditorialCard` Surface (NO Thick Rainbow Borders)**: Replace `2.4–3.2px` saturated red/blue/green/brown outlines with the exact Intro/Outro surface token: `#fffdf8` fill + `1.2px` warm hairline stroke (`rgba(133,96,32,0.22)`) + subtle soft drop shadow (`0 12px 28px rgba(31,29,26,0.06)`) (NO left vertical accent stripe).
3. **ZERO System Emojis in Body Graphics**: Strictly ban `⚡`, `⚠`, `★`, `🎲`, `👍`, `♻`, `✂` in SVG diagrams; use clean geometric dots, thin hairlines, or crisp monospace tags (`ACTIVE`, `MAX`, `WARNING`).
4. **Restrained 2-Accent Discipline per Screen**: Limit any single frame to **1 primary accent** (emerald `#0f766e`) + **1 contrast/alert accent** (terracotta `#c85a32` or antique brass `#9a6b1f`). Never clash 4 saturated primaries at once.

---

## v3.2 Layout Safe-Box & HUD Separation Iron Laws (布局安全框与防越界红线)

To eliminate text overflow, camera-zoom edge clipping, and tight vertical collisions:
1. **HUD & Stage Physical Separation**: Place the top Act Header (`y=48..88`) and bottom `FormulaRail` (`y=824..892`) in a static HUD `<svg>` layer **outside** `<SlowCameraRig>`. Never scale HUD elements with camera drift.
2. **Centered 1600px Safe Box & 2.5% Camera Cap**: Lock all stage content strictly inside `x ∈ [160, 1760]` and `y ∈ [130, 774]`, and cap `SlowCameraRig` to `1.00 → 1.025` (max `2.5%` drift) so peak zoom always preserves generous margins.
3. **Auto-Fit `FormulaRail` (Zero Pill Overflow)**: Compute pill width dynamically from character visual units (CJK `1.85`, ASCII `1.0`, capped at `1560px`) and auto-scale font size (`21.5px → 16px`) for long formulas so text never overflows the rounded border.
4. **Minimum Vertical Clearance (`>= 36px`)**: Enforce at least `36px` vertical breathing room between any stacked modules (e.g., subtitle vs dimension brackets, bar chart labels vs bottom conclusion cards, card rows vs `FormulaRail`). Always inspect end-state stills before full render.

---

## v3.3 Paper-Scribe 3-Tier Drawing Tempo & Craft Polish (纸上手绘三档画速与精修铁律)

1. **3-Tier Drawing Tempo (`pace: "fast" | "normal" | "hero"`)**:
   - **Fast (`240–380ms`, no nib dot)**: Small English eyebrow labels (`fontSize <= 17`), vertical dividers, ruler ticks, internal grid lines, high-frequency sub-cells — crisp and snappy, never dragging narration.
   - **Normal (`480–640ms`, subtle nib)**: Standard `EditorialCard` perimeter traces, regular conclusions, bar/block growth — finishes right as the clause lands.
   - **Hero (`860–1180ms`, prominent nib + full stroke)**: Chapter headlines, 3D wireframe outlines, core `FormulaRail` equations, and critical limit lines — deliberate ceremonial brushstroke that locks viewer attention.
   - **True Manim `Write()` & `Create()`**: `RevealText` animates per-character SVG `<tspan>` `strokeDashoffset` → `fillOpacity` (never choppy `slice()` popping); `EditorialCard` traces its rounded perimeter via `pathLength={1000}` before washing in warm ivory `#fffdf8`; key charts (3D cubes, stacked bars, rulers) trace wireframes/axes before filling color.
2. **NO Dotted-Zero Monospace Fonts**: Always set `MONO = "'Inter', 'Noto Sans CJK SC', 'DejaVu Sans', sans-serif"` so large KPI numbers (`320 GB`, `1,000,000`) render clean open zeros instead of Linux `DejaVu Sans Mono`'s dotted `0`.
3. **NO Left Vertical Accent Stripe on Cards**: `EditorialCard` uses pure uniform hairline border (`rgba(133,96,32,0.24)`) + subtle drop shadow only.
4. **SVG `<text>` Baseline Compensation & Symmetric Opener Spacing**: Account for ascender height (`~0.85 × fontSize` above SVG `y` baseline) when spacing stacked elements; center chapter openers at `translate(960, 500)` with pill at `y=-132.. -94`, headline baseline `y=0`, subtitle baseline `y=74` (`~30px / 32px` symmetric gaps).
5. **Continuous Multi-Packet Streams & Architectural Rulers**: Never animate a single capsule with raw `t % 1` (causes glitchy teleport snaps that look frozen); use `>= 3` staggered packets with `Math.sin(ph * Math.PI)` edge-fade envelopes + directional chevrons. Replace aimless oscillating bars with calibrated architectural rulers (`0 → 1,024 → 4,096`) and a single smooth-settling cursor.

---

## v3.4 High-CTR Papercraft Cover & MP4 Embedded Cover Standard (高点击率「纸艺解剖室」封面与内嵌规范)

片内 6.8s Apple Bento 封面服务于全屏沉浸，平台信息流缩略图（B站 / YouTube）必须解耦为**高对比单主体纸艺封面**并无损写入 MP4 封面轨：
1. **系列统一视觉规范（「大模型解剖室」纸艺风）**：
   - **底色与光照**：暖手工羊皮纸底（`#efe6d6`）配柔和侧向棚拍光影，与正片视觉基因 100% 统一。
   - **左上系列徽章**：深森绿（`#1c3526`）手绘毛笔刷底块配暖白系列名 + 手撕米白纸片配赤陶红（`#a83214`）斜粗体集数（如 `大模型解剖室 · EP.01`）。
   - **左侧两行冲突大字**：超粗衬线/书法感汉字，上行赤陶红（`#a83214`）抛反常识/数字痛点，下行深森绿（`#1c3526`）抛悬念提问，底部配一笔鼠尾草绿手绘下划线。
   - **右侧单主体 3D 纸艺奇观**：整屏只放 1 个与本集核心机制强绑定的 3D 纸艺模型（如汉字切碎吐数字 ID、机械骰子卷概率纸龙卷、百万气泡纸山压迫深绿双风扇 GPU），缩到手机 1/4 屏宽依然一眼看清。
2. **MP4 封面轨无损内嵌（不破坏 6.8s 片头动画）**：
   - 交付成片时用 `ffmpeg` 无损拷贝原视频与音频流并写入官方 `attached_pic` 封面轨：
     `ffmpeg -y -i video.mp4 -i cover.png -map 0:v:0 -map 0:a:0 -map 1:v:0 -c:v:0 copy -c:a copy -c:v:1 png -disposition:v:1 attached_pic -movflags +faststart video_with_cover.mp4`
