---
name: visual-poetry-shorts
description: Produce 10 to 15 second 3:4 vertical minimalist visual-poetry short films (1080x1440, 30fps or 60fps) for Douyin and Xiaohongshu using true 3D Blender Cycles (cantilever wind deformation, travelling gust physics, native shutter motion blur, optical DoF, and zero-noise Emission/Toon shading), paired with 48kHz procedural Foley and felt-piano soundtracks, enforced by a mandatory 7-point realism self-review gate. Use whenever the user asks to create or replicate minimalist healing aesthetics, Klein Blue or summer cerulean sky shorts, twilight lavender dandelion films, pure white studio wind/flower films, spatial text physics (3D occlusion, wake turbulence, floor coverage, water-ripple refraction), paper cranes or paper planes shorts, or Douyin/Xiaohongshu visual poetry videos (极简视觉诗、克莱因蓝短视频、治愈系美学动画、空间文字交互、水波折射文字、风吹落花、纸鹤乘风、蒲公英、晴空纸飞机、抖音极简浪漫短片、复刻爱核桃的松鼠风格).
---
# Visual Poetry Shorts (v2.0)

Produce 10 to 15 second 3:4 vertical (`1080x1440`, `30fps` or `60fps`) minimalist visual-poetry short films built on true 3D Blender Cycles physical realism, non-uniform travelling wind gusts, spatial text interaction, and a strict 7-point self-review gate.

## When to Use

- The user wants an original minimalist visual-poetry short film for Douyin or Xiaohongshu (Klein Blue sky, summer cerulean sky, twilight lavender dusk, pure white studio).
- The user wants to replicate or adapt a 10 to 15 second atmospheric visual-art short (floating umbrellas, wind-blown blossoms opening glass doors, falling petals refracting text on water, origami cranes, blowing dandelions, paper planes).
- The user wants a film centered on physical text interaction (3D depth occlusion, wake-turbulence rippling, floor coverage, or water-ripple refraction) without voiceover or UI cards.
- Do not use this skill for long-form Remotion explainers, code sandboxes, or voiceover-synced MVs; route those to `video-clone-transfer`.

## The 5 Core DNA Laws (What Makes This Genre Work)

Every winning film in this genre obeys all five laws (detailed palettes, hooks, and failure anti-patterns live in `references/visual_grammar.md`):

1. **High-Purity Single-Color Canvas x Crisp White Silhouette**: Use one clean, breathable, high-clarity color field (Klein Blue, Summer Cerulean, Twilight Lavender, Pure White) paired with a crisp white or luminous hero silhouette for instant 0.1-second graphic pop. Avoid dark muddy scenes cluttered with noisy background bokeh orbs.
2. **1-to-Many Swarm Scale With Breathing Room**: Build scale contrast from 1 hero to a swarm and back to calm, while preserving generous open negative space (for example, 4 to 8 paper planes visible simultaneously out of ~19 total, never 56 clogging the sky).
3. **Non-Uniform Travelling Wind-Gust Physics**: Drive motion with visceral, asymmetric gusts (`slow calm glide -> sudden 2.5x to 3x gust surge, climb, and bank with Cycles shutter motion blur -> buoyant deceleration and elastic recovery`). Never use uniform conveyor-belt speeds or flat constant gravity.
4. **One Signature Kinetic Hook**: Never settle for objects simply floating left to right. Include one memorable spatial or physical twist: real-time 3D mid-air origami folding, windward-bald vs. leeward-tuft stripping, a 360-degree vertical loop-the-loop with a 1px white slipstream arc, or text letters rippling in the wake turbulence.
5. **Natural Continuous Finale (No Artificial UFO Hover)**: Keep wind direction and physics honest all the way to the final frame. Never magnetically snap a final seed or plane to dead center and freeze it in mid-air, and never leave a lone seed sticking straight up on a bald stem for 3 seconds.

## Workflow

### Step 1: Concept Pitch & User Sign-Off (Before Coding)

- **If replicating a reference video**: Inspect metadata with `ffprobe`, extract dense frames (`2 fps` or consecutive single frames around wind reversals), and inspect via `view_file` before coding.
- **If designing an original piece**: Pitch the single-color palette, iconic motif, signature kinetic hook, spatial text interaction, and 3-act wind timing in text first. Wait for user confirmation before writing render scripts.

### Step 2: Engine Selection (True 3D Blender Cycles Default)

Full production code patterns live in `references/dual_engine_patterns.md`:

- **Engine A - Headless Blender 3.4 Cycles (Default for 95% of Films)**: Always use true 3D Blender Cycles for organic botanicals (dandelions, flowers), origami (cranes, paper planes, book pages), glass/water droplets (`IOR 1.333`), and 3D wind ribbons. Pair `ShaderNodeEmission` + `ShaderNodeNewGeometry` / `ShaderNodeLayerWeight` (`samples = 3-5`, `use_denoising = False`) with real 85mm camera Depth of Field (`use_dof = True`) and native Cycles 3D Motion Blur (`use_motion_blur = True`).
- **Engine B - Python PIL + NumPy (Strict Escape Hatch Only)**: Use ONLY when the core effect is genuine per-pixel 2D water-ripple UV refraction or 1,500+ tiny blossoms where 2D math beats ray tracing. Never use 2D PIL sprites or fake 2D ellipses to approximate 3D tumbling botanicals or macro droplets.

### Step 3: Mandatory 4-Frame Preview & 7-Point Self-Review Gate

Never render all 330 or 660 frames blind. First render 4 decisive moments (opening calm, peak gust/hook, mid-transition, finale) into a 2x2 grid (`review4.png`) and inspect it ruthlessly via `view_file`:

1. **Anti-Fake / Anti-Sticker Check**: Do repeating elements tumble in true 3D with varied silhouettes and optical DoF, or do they look like copy-pasted 2D stickers?
2. **Real Wind Deformation**: Do stems bend as a rooted multi-segment cantilever arc (never a stiff bottom-hinged stick), and do still-attached petals/seeds comb downwind instead of staying rigid like a plastic hedgehog?
3. **Visual Mass Conservation**: If a second gust clears remaining elements, does the visible clump count match what flies away (no compressed-sliver "magic multiplication" illusion)?
4. **Breathing Room & Graphic Pop**: Is the backdrop clean, silky (stretched cirrus wisps, zero square-grid blobby noise), and uncluttered with generous negative space?
5. **Non-Uniform Gust Dynamics**: Can you literally feel the velocity contrast between calm glide (sharp) and peak gust (steep bank + native Cycles shutter motion blur + 1px wind ribbon)?
6. **Spatial Text Interaction**: Is the centered typewriter text crisp, restrained, and unmistakably occluded, covered, or physically disturbed by the motif?
7. **Natural Continuous Finale**: Does the closing act obey the same real wind physics and mood as Acts 1 and 2, with zero artificial hovering or awkward lingering?

**Hard Rule**: Fix every single failed check and re-render `review4.png` BEFORE showing the preview to the user. Only proceed to full rendering once the user approves the 4-frame look.

### Step 4: Synthesize Synced 48kHz Audio & Full Render in `/tmp`

- **Soundtrack**: Synthesize a 48kHz stereo 3-act WAV synced directly to the exact gust peak timestamps (e.g., `scripts/synth_ambient_audio.py` or a bespoke script with left-to-right stereo pan sweeps, low wind rumble, crisp Foley, and warm felt-piano chords).
- **Disk-Safe Chunked Rendering**: Render intermediate JPG frames into `/tmp/<project>_frames` (never filling the workspace disk) and skip existing frames so batches of `<= 110` frames stay safely under the 10-minute command timeout.
- **Encode Final MP4** to workspace output:

```bash
ffmpeg -y -framerate 30 -i /tmp/<project>_frames/f_%04d.jpg \
  -i work/soundtrack.wav \
  -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart \
  output/final_30fps.mp4
```

### Step 5: Mandatory 12-Frame Final Self-Review & Delivery

Verify resolution (`1080x1440`), duration, frame rate, and 48kHz stereo audio via `ffprobe`. Extract a 12-frame audit sheet directly from the final MP4 via `scripts/build_audit_sheet.py` and inspect it via `view_file` against all 7 checks before presenting the MP4 with `google:show_file`. Pair the delivery with 3 minimalist Douyin captions, 4 to 5 focused hashtags, and a recommended cover-frame timestamp.

## Gotchas

- **Cycles Motion Blur silently fails without keyframes**: Setting `obj.location` per frame without `keyframe_insert` produces zero motion blur. Always clear old animation data and insert keyframes at `f-1`, `f`, and `f+1` on camera, stem segments, head, and motifs before calling `scene.frame_set(f)`.
- **Blender `OPENIMAGEDENOISE` missing on Debian builds**: Keep `scene.cycles.use_denoising = False` and use Emission + Normal/LayerWeight shaders for instant noise-free frames.
- **Parent `hide_render` does not hide child meshes**: Always toggle `hide_render` directly on each mesh or curve object.
- **Branch ordering for delayed off-screen actors**: Check special off-screen entrance roles (`if role == "dusk_drifter":`) BEFORE `if dt < 0.0:`, or they will briefly sit attached on the hero object and teleport.
- **Negative `dt` fractional powers crash Python**: Always guard `max(0.0, dt) ** 1.35` when evaluating `f-1` keyframes near `t0`.
