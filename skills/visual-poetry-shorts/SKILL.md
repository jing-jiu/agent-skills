---
name: visual-poetry-shorts
description: Produce 10 to 15 second 3:4 vertical minimalist visual-poetry short films (1080x1440, 60fps) for Douyin and Xiaohongshu using headless Blender 3D Cycles (zero-noise Toon/Emission shading and real optical DoF) or Python PIL/NumPy 2D optical physics, paired with procedural 48kHz Foley and felt-piano soundtracks, enforced by a mandatory pre-delivery realism self-review gate. Use whenever the user asks to create or replicate minimalist healing aesthetics, Klein Blue sky shorts, pure white studio wind/flower films, spatial text physics (3D occlusion, floor coverage, water-ripple refraction), paper cranes or floating motif shorts, or Douyin/Xiaohongshu visual poetry videos (极简视觉诗、克莱因蓝短视频、治愈系美学动画、空间文字交互、水波折射文字、风吹落花、纸鹤乘风、抖音极简浪漫短片、复刻爱核桃的松鼠风格).
---
# Visual Poetry Shorts

Produce 10 to 15 second 3:4 vertical (`1080x1440`, `60fps`) minimalist visual-poetry short films with zero voiceover, spatial text that physically interacts with the scene, custom 48kHz procedural Foley and felt-piano soundtracks, and a mandatory visual realism self-review before any delivery.

## When to Use

- The user wants an original minimalist visual-poetry short film for Douyin or Xiaohongshu (Klein Blue sky, pure white studio, twilight minimalism).
- The user wants to replicate or adapt a 10 to 15 second atmospheric visual-art short (for example, floating umbrellas, wind-blown blossoms opening glass doors, falling petals refracting text on invisible water, or origami cranes catching the wind).
- The user wants a short film built around physical text interaction (3D occlusion, particle coverage, or optical water-ripple refraction) rather than spoken narration or UI cards.
- Do not use this skill for long-form Remotion explainers, code sandboxes, or voiceover-synced MVs; route those to `video-clone-transfer`.

## Core Aesthetic Formula

Every film in this genre relies on four disciplined constraints (see `references/visual_grammar.md` for palettes, typography, and pacing tables):

1. **Pure Single-Color Backdrop**: Use one uninterrupted atmospheric field such as Klein Blue (`#163BDE` vertical gradient), Pure Studio White (`#FFFFFF`), or Twilight Lavender with subtle cloud/grain depth so motion and negative space carry the entire frame.
2. **Single Iconic Motif**: Commit to one clean visual subject (upside-down umbrellas, origami cranes, dandelions, falling blossoms, glass doors) rather than cluttering the stage with multiple props.
3. **Spatial Text Physical Interaction**: Never paste flat subtitles over the video. Place one delicate centered typewriter line inside the world so the scene physically touches it via one of three modes: 3D depth occlusion, floor particle coverage, or radial water-ripple refraction.
4. **Three-Act Wind/Water Arc (11s Default)**:
   - **Act 1 (0.0s to 1.5s)**: Minimal stillness plus tactile Foley onset (paper fold, door creak, distant wind, first ripple).
   - **Act 2 (1.5s to 8.5s)**: Gust or wave bloom with multi-depth motion, wind ribbons or ripples, and soft felt-piano arpeggio.
   - **Act 3 (8.5s to 11.0s)**: Graceful clearing that leaves one quiet hero element hovering or resting beside the text.

## Workflow

### Step 1: Forensic Extraction (Replication) or Concept Sheet (Original)

- **If replicating a reference video**: Inspect metadata with `ffprobe`, extract dense frames (`2 fps` or single-frame tracking for fast counter-flow motion), and inspect via `view_file` before writing any render code. Never guess motion direction or depth layering from sparse frames.
- **If designing an original piece**: Lock four parameters before coding: backdrop mood, single motif, text line plus physical interaction mode, and 3-act timing.

### Step 2: Select the Render Engine

Choose one primary engine based on the physics and realism required (full code patterns live in `references/dual_engine_patterns.md`):

- **Engine A - Headless Blender 3.4 Cycles (Default for 3D Geometry and Organic Botanicals)**: Use for origami folding, 3D flocks, dandelions, glass doors, suspended objects, wind ribbons, and true perspective depth occlusion. Build real 3D meshes with 3-axis tumbling and real camera Depth of Field (`use_dof = True`) so foreground elements blur optically instead of looking like flat pasted stickers. Pair `ShaderNodeEmission` + `ShaderNodeLayerWeight` / `ShaderNodeNewGeometry` (`samples = 2-8`, `use_denoising = False`) for noise-free CPU rendering even when `OPENIMAGEDENOISE` is absent.
- **Engine B - Python PIL + NumPy 60fps (Escape Hatch for 2D Optical Physics)**: Use only when the hero effect is genuine per-pixel 2D refraction (radial water ripples, raindrop convex-lens refraction on misted glass) or ultra-dense 1,500 to 2,500 fine petals where 2D math beats ray tracing. Never use a single repeated 2D stamp sprite to fake 3D tumbling botanical subjects.

### Step 3: Synthesize the 48kHz Three-Act Soundtrack

Generate a matching stereo 48kHz WAV track timed to the exact Act 1 / Act 2 / Act 3 cues using `scripts/synth_ambient_audio.py`:

```bash
python3 scripts/synth_ambient_audio.py \
  --mode paper \
  --duration 11.0 \
  --out work/soundtrack.wav
```

Supported modes are `paper` (origami fold Foley + wind + Dmaj9 felt piano), `wind` (door/gust swell + soft chimes + piano), and `water` (water drops + breeze + sparse harmonic piano).

### Step 4: Mandatory Visual Realism Self-Review Gate (Before Full Render)

Never render all 660 frames blind, and never deliver a video without passing a strict **critical self-review** first. Render 4 to 12 key frames across all three acts, stitch them via `scripts/build_audit_sheet.py`, and inspect them with `view_file`:

```bash
python3 scripts/build_audit_sheet.py \
  --frames-dir work/frames \
  --fps 60 \
  --out work/preflight_12.png
```

Grade the preview ruthlessly as a real Douyin viewer across five hard criteria:

1. **Anti-Fake / Anti-Sticker Check**: Do repeating elements (seeds, petals, cranes) show genuine 3D angle variation and optical depth-of-field, or do they look like the same 2D clip-art stamp copy-pasted across the frame?
2. **Material & Silhouette Fidelity**: Do organic stems, paper folds, or water surfaces have realistic tapering, backlit rim translucency, or shaded facet contrast instead of stiff MS-Paint vector lines?
3. **Atmospheric Depth**: Does the backdrop feel alive (subtle dusk clouds, Mist depth haze, Fog Glow halation, fine 35mm film grain) rather than a flat mathematical PPT gradient?
4. **Spatial Text Interaction**: Is the text crisp, restrained, and unmistakably occluded, covered, or optically refracted by the motif?
5. **Motion Arc & Composition**: Does the frame balance negative space cleanly across Act 1, Act 2 peak, and the solo Act 3 finale without clipping or dead empty gaps?

**Hard Rule**: If ANY of the five checks feels fake, stiff, or underwhelming, STOP and fix the geometry, shader, lighting, or engine choice right away, then re-render the review grid until you would genuinely post it yourself. Do not ship a mediocre first pass just because it rendered without errors.

### Step 5: Chunked 60fps Render, Mux, and Mandatory Final Self-Review

- **Chunked Resume-Safe Rendering**: Always skip existing `f_XXXX.jpg` frames in the render script and batch CPU Blender renders in chunks of `<= 175` frames so each shell invocation finishes safely under the 10-minute command timeout.
- **Final H.264 + AAC Mux**:

```bash
ffmpeg -y -framerate 60 -i work/frames/f_%04d.jpg \
  -i work/soundtrack.wav \
  -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart \
  output/final_60fps.mp4
```

- **Mandatory Pre-Delivery Final Review**: Verify duration, resolution (`1080x1440`), frame rate (`60/1`), and audio stream with `ffprobe`. Extract a 12-frame final audit sheet directly from the encoded MP4 (`scripts/build_audit_sheet.py --video output/final_60fps.mp4 --out work/final_audit_12.png`, or `--ref` + `--clone` for replications) and inspect it via `view_file` against the same five realism criteria before presenting the MP4 with `google:show_file`.
- **Publishing Copy**: Pair the delivered video with minimalist Douyin/Xiaohongshu title options and 4 to 5 focused hashtags from `references/visual_grammar.md` when requested.

## Gotchas

- **Blender `OPENIMAGEDENOISE` missing on Debian builds**: Setting `scene.cycles.denoiser = 'OPENIMAGEDENOISE'` throws a `TypeError`. Keep `scene.cycles.use_denoising = False` and rely on pure Emission + LayerWeight/Normal shading for instant noise-free output.
- **Parent `hide_render` does not hide child meshes in Blender**: Setting `empty.hide_render = True` leaves child meshes visible in the render. Always toggle `hide_render` directly on each mesh or curve object.
- **2D stamp repetition makes organic scenes look fake**: Never copy-paste one flat 2D sprite 150 times for botanical subjects like dandelions; use true 3D instanced geometry in Blender with 3-axis tumbling and real camera DoF.
- **Flat pure-white geometry loses silhouette against bright skies**: Tint shaded origami or petal facets with a cool sky-matched shadow tone (for example `(0.58, 0.72, 0.98)` against Klein Blue) so 3D folds stay razor-sharp.
- **Sparse 10-frame sampling hides counter-flow reversals**: When replicating fast wind or wave scenes, inspect consecutive single frames around wind-up moments to catch direction reversals and near/far counter-flow layers.
