# Dual-Engine Implementation Patterns

## Engine A: Headless Blender 3.4 Cycles (CPU Fast & Noise-Free)

### 1. Render Settings (Zero Noise Without OpenImageDenoise)

Debian bookworm Blender 3.4 builds omit `OPENIMAGEDENOISE`. Achieve crisp, zero-noise 1080x1440 frames in ~3 seconds/frame on 2 vCPUs by pairing Cycles `samples = 2` with pure Emission + Normal-Dot Toon shaders:

```python
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 2
scene.cycles.use_adaptive_sampling = False
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 1
scene.cycles.diffuse_bounces = 0
scene.cycles.glossy_bounces = 0
scene.cycles.transparent_max_bounces = 4
scene.render.resolution_x = 1080
scene.render.resolution_y = 1440
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 95
```

### 2. Crisp Origami / Petal Two-Tone Normal Shader

Instead of diffuse lighting (which introduces Cycles path-tracing noise at low samples), compute `dot(Normal, LightDir)` directly in shader nodes and blend between pure white highlight and a cool sky-tinted shadow facet:

```python
def make_crisp_paper_mat(name="PaperMat", light_col=(1.0, 1.0, 1.0, 1.0), shadow_col=(0.58, 0.72, 0.98, 1.0)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    emit = nt.nodes.new('ShaderNodeEmission')
    mix = nt.nodes.new('ShaderNodeMixRGB')
    geom = nt.nodes.new('ShaderNodeNewGeometry')
    dot = nt.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = (0.35, -0.55, 0.76)

    ramp = nt.nodes.new('ShaderNodeMapRange')
    ramp.inputs['From Min'].default_value = -0.25
    ramp.inputs['From Max'].default_value = 0.55

    mix.inputs['Color1'].default_value = shadow_col
    mix.inputs['Color2'].default_value = light_col

    nt.links.new(geom.outputs['Normal'], dot.inputs[0])
    nt.links.new(dot.outputs['Value'], ramp.inputs['Value'])
    nt.links.new(ramp.outputs['Result'], mix.inputs['Fac'])
    nt.links.new(mix.outputs['Color'], emit.inputs['Color'])
    nt.links.new(emit.outputs['Emission'], out.inputs['Surface'])
    return mat
```

### 3. Atmospheric Mist & Fog Glow Compositor

Enable `view_layer.use_pass_mist = True`, set `world.mist_settings.start = 8.0` and `depth = 26.0`, then composite over a 2D gradient `sky_bg.png` with a subtle `CompositorNodeGlare` (`glare_type = 'FOG_GLOW'`, `quality = 'LOW'`, `threshold = 0.92`, `mix = -0.65`) for dreamy highlights without washing out thin lines.

### 4. Resume-Safe Chunked Rendering Loop

Always accept `start_f` and `end_f` from CLI (`blender -b --python render.py -- render 0 174`) and skip existing frames:

```python
out_path = os.path.join(FRAMES_DIR, f"f_{f:04d}.jpg")
if os.path.exists(out_path) and os.path.getsize(out_path) > 5000:
    continue
```

## Engine B: Python PIL + NumPy 60fps 2D Optical Physics

Use Engine B when the signature visual effect is 2D optical refraction or thousands of fine blossoms/particles:

- **Radial Water-Ripple Refraction**: Maintain a list of active ripples `(cx, cy, t0, speed, wavelength, amp)`. For each frame, compute the radial offset map `dr = amp * sin(2*pi*(r - v*dt)/wl) * exp(-decay*dt) * envelope(r)` over a NumPy meshgrid, remap the text layer via bilinear sampling (`np.clip` + weighted 4-neighbor blend), and overlay 1px gapped white arcs along the crest radii.
- **Swaying Fractal Branches**: Generate recursive Bezier/polyline branches once with per-segment phase offsets, then apply harmonic wind-angle deflection (`theta(t) = theta0 + amp * depth_factor * sin(w*t + phase)`) per frame at 60fps.
- **Dense Particle Fields**: Vectorize position, velocity, curl-noise eddy perturbation, and flutter rotation in NumPy arrays so 1,500 to 2,500 sprites render at ~0.15s/frame on CPU.
