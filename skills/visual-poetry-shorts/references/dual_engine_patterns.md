# Production Blender Cycles & Physics Recipes (v2.0)

## 1. Noise-Free Fast Cycles Setup With Real DoF & Motion Blur

Debian bookworm Blender 3.4 lacks `OPENIMAGEDENOISE`. Pair pure `ShaderNodeEmission` + `ShaderNodeNewGeometry`/`ShaderNodeLayerWeight` with `samples = 4`, real 85mm camera DoF, and native 3D shutter motion blur:

```python
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 4
scene.cycles.use_adaptive_sampling = False
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 0
scene.cycles.glossy_bounces = 0
scene.cycles.transparent_max_bounces = 4
scene.render.resolution_x = 1080
scene.render.resolution_y = 1440
scene.render.fps = 30
scene.render.film_transparent = True
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.48

cam_data.lens = 85.0
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 11.5
cam_data.dof.aperture_fstop = 0.95  # 0.95 for macro botanicals, 1.45 for flying origami
```

## 2. Mandatory Keyframing Pattern for Native Cycles Motion Blur

Cycles computes object motion blur by interpolating keyframes across `[f - shutter/2, f + shutter/2]`. Never just assign `obj.location` without keyframing:

```python
def set_frame_with_motion_blur(f, scene, animated_objs, eval_fn):
    for o in animated_objs:
        if o.animation_data:
            o.animation_data_clear()
    for kf in (f - 1, f, f + 1):
        t = max(0.0, kf / FPS)
        eval_fn(t, kf)  # assigns location/rotation_euler and calls keyframe_insert(..., frame=kf)
    scene.frame_set(f)
```

## 3. 16-Segment Cantilever Elastic Plant Stem (Zero Rigid-Stick Look)

Keep root firmly vertical (`s = 0`) and bow the upper half smoothly (`theta(s) = theta_tip * s^1.65`) while preserving exact constant arc-length `L`:

```python
def compute_cantilever_chain(t, stem_root, stem_len=2.18, n_segs=16):
    theta_tip = eval_stem_tip_angle(t)  # peaks ~0.70 rad (~40 deg) during strong gust
    seg_len = stem_len / n_segs
    pos = stem_root.copy()
    seg_states = []
    for k in range(n_segs):
        s_mid = (k + 0.5) / n_segs
        theta = theta_tip * (s_mid ** 1.65)
        seg_states.append((pos.copy(), theta))
        pos += Vector((math.sin(theta) * seg_len, 0.0, math.cos(theta) * seg_len))
    return seg_states, pos.copy(), theta_tip * 1.05
```

Keyframe ALL 16 stem segments alongside `head_empty` and seeds so the entire plant shares unified Cycles motion blur.

## 4. Downwind Combing & Spatial Windward Stripping

Still-attached petals or dandelion seeds must bend downwind like soft hair in a gale before tearing free, and strip spatially from windward (`nx = -1`) to leeward (`nx = +1`):

```python
# Attached seed combing
wind_dir = Vector((0.95, 0.0, 0.30)).normalized()
comb_w = min(0.76, eval_wind_force(t) * seed_flex)
bent_dir = (n_world.lerp(wind_dir, comb_w) + flutter_vec).normalized()
q = Vector((0, 0, 1)).rotation_difference(bent_dir)

# Spatial windward-to-leeward split (~86% Gust 1, ~14% countable leeward tuft for Gust 2)
if nx + jitter < 0.64:
    t_det = 1.52 + np.clip((nx + 1.0) / 1.64, 0.0, 1.0) * 0.74 + rng.uniform(0.0, 0.14)
else:
    role = "gust2"
    t_det = 3.08 + np.clip((nx - 0.64) / 0.36, 0.0, 1.0) * 0.40 + rng.uniform(0.0, 0.14)
```

## 5. Travelling Non-Uniform Wind-Gust Integrator (For Paper Planes & Cranes)

Never move flying motifs at constant linear velocity. Pre-integrate a 60Hz trajectory driven by asymmetric travelling gusts (`slow lazy float -> sudden 3x surge & thermal climb -> buoyant deceleration`):

```python
def asym_gust(t, t_peak, attack, release):
    dt = t - t_peak
    s = attack if dt < 0.0 else release
    return math.exp(-0.5 * (dt / s) ** 2)

def wind_gust_field(t, x_lag=0.0):
    tau = t - x_lag
    gust = asym_gust(tau, 1.95, 0.22, 0.68) + 1.15 * asym_gust(tau, 4.85, 0.24, 0.82)
    return 2.65 * gust, 1.35 * gust - 0.14 * (1.0 - min(1.0, gust))
```

Use finite differences on the pre-integrated spline (`pos(t + eps) - pos(t - eps)`) to align the nose tangent exactly and derive aerodynamic banking roll from both `gust` intensity and turn curvature.

## 6. Silky Sky Clouds (Avoiding Square-Grid Blobs) & `/tmp` Frame Staging

- **Never** generate clouds with isotropic square-grid upscaling (`(H//260, W//260)`), which creates pillowy checkerboard artifacts. Instead, upsample horizontally stretched grids (`Image.fromarray(rng.uniform(0, 255, (10, 4))).resize((W, H), Image.BICUBIC)`) at subtle amplitude (`+18` RGB max) plus fine Gaussian film grain (`std = 0.9-1.6`).
- **Always** write intermediate JPG sequences to `/tmp/<project>_frames` (multi-GB `tmpfs`) and save only the final encoded MP4 into `artifacts/file_generation/ttl=63d/output/` so workspace storage never runs out of space.
