# Proven Video Motion Archetypes

Use these four battle-tested skeletons when the user wants style transfer without uploading a brand-new reference video, or as structural references when analyzing similar MVs and explainers.

## Archetype A: 30fps Anime PV Card-Reveal & High-Energy Pop Cutout

Best for character-driven songs, tech/gaming satire, idol/anime PVs, and multi-character rosters.

- **Spec**: `1280x720`, `30fps`.
- **Act 1-3 (Character Intro Cards)**:
  - Crisp light graph-grid paper (`#f7f7fb` + subtle 36px grid).
  - Left side: low-opacity (`0.12-0.14`) ghosted character watermark, bold kicker (`48px`), giant condensed display text (`195-205px`, `scaleX(0.85)`) with the middle keyword highlighted in the character's accent color, and a wide tilted (`-7.5deg`) bottom-left ribbon badge + 4 accent dots.
  - Right side: pixel-exact solid-color character silhouette (`width: 730px`) that transitions to full-color via concentric rotating SVG arcs + radial `clipPath: circle(...)` reveal.
  - Card-to-card transition: heavy horizontal motion-blur whip-pan (`translateX` + `blur(24-28px)`).
- **Act 4 (Pop-Stripe Cutout + Skyline Pan)**:
  - Continuously sliding diagonal stripes (`rotate(-24deg)`) behind a true transparent character cutout pulsing on beat, with 4-point star eye glints.
  - Seamless horizontal world pan (`2560px` wide stage) sliding into a pastel vector skyline featuring the rest of the cast.
- **Act 5 (Target Lock -> Charge Ring -> Sword Slash)**:
  - Dark tech grid (`#0f0d1c`) with terminal prompt (`> select_target(...)`) and dual tilted character cards featuring bottom dark gradients, `+ SCAN` tags, and an animated crosshair reticle switching active targets.
  - Extreme eye close-up with glowing circular charge ring (`17% -> 100%`) followed by a diagonal white sword-slash bar expanding to wipe into the chorus.
- **Act 6 (Hardware/Data Climax)**:
  - 3D isometric hardware/data centerpiece (`perspective(900px) rotateX(54deg)`) with metallic pins and PCB traces -> rapid flatten + radial blast -> grid/matrix assembly smashing through a dark ceiling with falling debris -> dark 3D glowing bokeh particle lattice finale.

## Archetype B: 60fps Single-Stage Continuous Morphing

Best for sarcastic monologue rap, workplace/developer comedy, SaaS/product roasts, and minimalist kinetic typography.

- **Spec**: `1280x720`, `60fps`.
- **Core Rule**: Zero slide cuts. Every visual element morphs continuously from the previous element on one unified stage (e.g., a progress bar stretches into a timeline, a button expands into a modal, a clock face rotates into a gauge).
- **Visual System**: Clean editorial canvas, high-contrast typography, spring physics with tight overshoot, crisp geometric SVG icons and bespoke domain props (never reskinned from unrelated apps).
- **Pacing**: Micro-beat hits every 0.25-0.5s with continuous secondary motion (floating particles, subtle scale breathing, progress counters) so no frame ever sits frozen.

## Archetype C: 30fps Warm Paper-Editorial Explainer & 3D Paper-Craft Metaphor

Best for AI/tech comparisons, product reviews, news briefings, and **~2-minute (120–150s)** narration-driven knowledge videos.

- **Spec**: `1280x720`, **strictly `30fps`**.
- **Canvas & Typography**:
  - Warm procedural parchment paper (`#efe6d6` via `scripts/gen_parchment_bg.py`), `Smiley Sans` (得意黑) display headings + `Noto Sans CJK SC` body, warm-outlined floating subtitles (`4.2px #3c342d` stroke, transparent background; **NO dark pill boxes**).
- **Zero Blank Chapter Holds & Dynamic 2D Camera Rig**:
  - Enter each chapter at frame 0 with persistent top-left `ChapterPill`, linked by `0.20–0.22s` cross-dissolves, wrapped in smooth `easeInOutCubic` 2D camera tracking (`scale: 1.12–1.26`).
- **Emphasis Restraint Rule**:
  - **Review/Comparison (`--tone review`)**: Double-bordered tilted Red Rubber Stamps + 4-frame decaying micro-shake (`±3.5px`).
  - **Objective Briefing (`--tone editorial`)**: NO screen shake, NO red stamps — use warm-amber highlighter sweep + flat aligned `EditorialTag` badges.

## Archetype D: 60fps Dual-Lens Codex Explainer (Interactive Debugger Sandbox × Borderless 3B1B × Apple Motion)

Best for **2–5 minute** deep-dive source-code internals, framework architectures, algorithm visualizations, and CS/systems explainers that must be **both instantly understandable and technically bulletproof**.

- **Spec**: `1280x720`, **`60fps`**, **strict `1.0x` natural human-speech narration** (never speed up voiceover; never write stiff textbook/press-release copy).
- **Unified Visual Skin (Da Vinci Optical Codex)**:
  - Warm parchment (`#efe6d6`), drifting studio sunbeam, subtle drafting grid, antique brass (`#b58938`) double folio frame & rivets, bottom brass vernier progress ruler.
  - Warm-outlined floating subtitles (`Smiley Sans` `34px`, `#fffdf8` fill, `4.5px #3c342d` stroke, `#ffe08a` warm-gold keyword highlights, zero dark pill boxes).
- **Mandatory 5s Opening Title & Closing Astrolabe**:
  - **Never jump straight into an IDE/debugger on frame 0.** Open with a ~5s rotating antique brass astrolabe title (`Title + Subtitle + Dual-Lens Pills`), then smoothly zoom (`sheetRange`) into the first Sandbox scene; close on a matching borderless astrolabe summary.
- **Dual-Lens Directing Architecture (Choose the Right Lens per Beat)**:
  1. **Lens A — Interactive Debugger Sandbox (Microscope, ~40% runtime)**: Use for line-by-line code execution, API/compile-output comparisons, memory/runtime cost proofs, and live UI results.
     - **3-Pane Layout**: Left = Step Debugger (animated execution cursor + staggered code cross-morphs on mode switches — never hard-cut!) + Execution Trace; Right-Top = Live Runtime Cost / Physical Heap Objects (visualize allocated objects as physical blocks that pop in / clear out); Right-Bottom = **Split `LIVE DOM` + `LIVE UI`** (always include a real rendered mini UI component with interactive button press & live value pop — never show code on both sides without real UI feedback!).
     - **Dynamic Focus Spotlight (`focusWindow`)**: Dim non-active panes to `opacity: 0.58` so only 1 pane is the absolute visual hero at any moment.
  2. **Lens B — Borderless 3B1B Geometric Canvas (Telescope, ~45% runtime)**: Use for structural *why* (DOM trees, VNode middle layers, doubly-linked lists, template cloning, event bubbling paths, algorithm plots).
     - Dissolve all Sandbox frames outward (`sheetRange`); keep `< 15` chars per anchor (zero explanatory text walls) and let pure spatial geometry + progressive `FlowingWire` paths carry the intuition.
  3. **One Living Component Throughout**: Anchor all acts to **the exact same concrete UI component** (e.g., a live price card) rather than inventing 5 unrelated toy examples.
- **Apple Motion Physics & Safe Camera Framing**:
  - Curves: `appleEnter (0.23, 1, 0.32, 1)`, `appleMorph (0.65, 0, 0.35, 1)`, `appleSheet (0.32, 0.72, 0, 1)`; SwiftUI springs (`stiffness: 380–420, damping: 30–32`).
  - **Safe Framing Redline**: Cap `PerspectiveCameraRig` at `scale <= 1.07, x ∈ [-20, +20]` in 3-pane Sandbox layouts (and `scale <= 1.14, x ∈ [-65, +65]` in 3B1B layouts) so cards never clip at screen edges and titles never collide with `CodexFolioHeader`.
- **Technical Rigor & Human-Speech Guardrails**:
  - **No vague metaphors**: Never use hand-wavy phrases like "一根线打过去" to hide real mechanics — state the exact mechanism in plain Chinese (e.g., "首次执行 `renderEffect` 记录订阅，数据变更直接触发 `setText` 原地改写 `nodeValue`").
  - **Code & Baseline Accuracy Audit**: Never strawman the baseline (e.g., don't attribute Vue 2 full-tree diffing to Vue 3 which already skips static nodes via Block Tree/PatchFlag); verify every DOM pointer (`child(n0, 1)` vs `firstChild`) and reactive wrapper (`renderEffect`); clearly distinguish compile-time switches from runtime deletion; never fabricate micro-timings (`0.01ms`); keep node counts 1:1 consistent across Heap, DOM Inspector, and 3B1B tree.
- **10ms Acoustic Lockstep & Chunked 60fps Delivery**:
  - Run `scripts/align_clauses_acoustic.py` (`300–3400Hz` voice-band envelope cross-correlation, `corr ~0.96–0.98`) so subtitles (`40ms` lead-in), lens switches, cursor steps, animations, and paper/brass Foley SFX share one single acoustic cue table.
  - Pre-flight with a **12-frame `still` sync grid** before full render; render 60fps videos `> 2 min` in `~5,000–7,000` frame muted chunks (`--concurrency=2`) + `ffmpeg -f concat` + AAC 192k mux.
