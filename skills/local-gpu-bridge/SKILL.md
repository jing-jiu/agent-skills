---
name: local-gpu-bridge
description: Connect Gemini to a user's local PC GPU (Windows or macOS, e.g., RTX 4060/4070/4080/4090) via a secure Google Drive Inbox/Outbox bridge for Blender Cycles OptiX 3D rendering, FFmpeg video encoding, and heavy local compute. Use whenever the user asks to set up a local GPU worker, render 3D scenes or videos on their own PC GPU, offload heavy Blender/FFmpeg/Python compute to a local machine, troubleshoot Google Drive GPU bridge sync, or dispatch remote GPU jobs (本地显卡渲染、本地4060、搭建本地GPU桥接、Google Drive桥接、本地Blender光追、OptiX渲染、连我本地电脑跑).
---
# Local GPU Bridge

Connect the cloud sandbox to a user's local Windows or macOS GPU over a zero-dependency, secure Google Drive `inbox`/`outbox` bridge. Use the cloud sandbox for scripting, audio synthesis, and visual inspection, and offload heavy Cycles OptiX 3D rendering or FFmpeg encoding to the local GPU for 20-40x speedup over cloud CPU.

## When to Use

- The user wants to set up their local Windows or macOS PC to accept rendering or compute jobs from Gemini.
- A task involves Blender Cycles path-tracing, OptiX hardware denoising, high-framerate 60fps video rendering, or heavy local Python/FFmpeg processing.
- The user mentions running a job on their local GPU (for example, RTX 4060/4090), troubleshooting `local_gpu_worker.py`, or checking `VisualPoetry_Bridge`.

## Architecture Overview

1. **Cloud Sandbox (Orchestrator)**: Generates scripts, textures, audio tracks, and structured `job_<name>.json` manifests; uploads jobs to Google Drive `inbox`; downloads preview/result files from `outbox` and performs visual QA.
2. **Google Drive for Desktop (Transport)**: Syncs `VisualPoetry_Bridge/inbox` and `VisualPoetry_Bridge/outbox` between cloud and local PC without exposing public ports or hitting tunnel WAF blocks.
3. **Local PC Worker (`scripts/local_gpu_worker.py`)**: Polls `inbox`, validates the shared secret, materializes files inside an isolated sandboxed `--work-dir`, executes whitelisted binaries (`blender`, `python`, `python3`, `ffmpeg`, `ffprobe`, `nvidia-smi`) with `shell=False`, streams live progress to terminal and `outbox/job_<name>_progress.json`, and copies declared `return_files` to `outbox`.

## Step 1: First-Time Local Environment Setup

Guide the user through these steps only if the local bridge is not yet installed:

1. **Locate or Create Bridge Folders on Google Drive**: Search Google Drive for `VisualPoetry_Bridge` containing `inbox` and `outbox`. Create them if absent.
2. **Install Prerequisites on Local PC**:

   - **Google Drive for Desktop**: Signed into the same Google account so `VisualPoetry_Bridge` syncs locally (for example, `G:\My Drive\VisualPoetry_Bridge` or `G:\我的云端硬盘\VisualPoetry_Bridge` on Windows). If behind a firewall, enable proxy TUN/system mode so Drive Desktop syncs smoothly.
   - **Python 3.10+**, **Blender 4.2 LTS** (for Cycles OptiX hardware ray-tracing and denoising), and **FFmpeg** (with `libx264` / `h264_nvenc`).
   - On Windows, if installing Blender to a custom drive (for example `D:\tools\Blender 4.2`), install via the official `.msi` or portable `.zip` rather than passing custom directory flags through `winget` (which can fail with MSI error `1639`). `scripts/local_gpu_worker.py` automatically detects common install paths and injects them into `PATH`.
   - Install `Pillow` (`pip install pillow`) on the local Python if preflight contact-sheet stitching is used.

3. **Deploy the Worker Script**: Upload bundled `scripts/local_gpu_worker.py` to Google Drive (or present it for download) and have the user place it in a clean folder (for example `D:\tools\GeminiWorker\local_gpu_worker.py`).
4. **Launch Worker with Secret & Isolated Work Dir**:

   ```bash
   python local_gpu_worker.py --work-dir D:\tools\GeminiWorker\work --secret <user_passphrase>
   ```

5. **Run a Ping Health Check**: Before dispatching any render, send a lightweight `job_local_ping.json` running `nvidia-smi`, `blender --version` (plus a 10-line Cycles `OPTIX`/`CUDA` device probe), `ffmpeg -version`, and `python --version`. Confirm `status=done` in `outbox/job_local_ping_result.json`.

## Step 2: Job Manifest Schema

Always upload valid JSON files named `job_<unique_name>.json` into `inbox`.

```json
{
  "job_id": "project_gpu_job",
  "secret": "<user_passphrase>",
  "total_frames": 900,
  "files": {
    "render.py": "<plain text UTF-8 script>",
    "texture.png": { "base64": true, "content": "<standard base64 string>" },
    "audio.wav": { "base64": true, "content": "<standard base64 string>" }
  },
  "steps": [
    ["python", "clean_frames.py"],
    ["blender", "-b", "-P", "render.py", "--", "--mode", "full", "--samples", "16"],
    ["ffmpeg", "-y", "-framerate", "60", "-i", "frames/f_%04d.jpg", "-i", "audio.wav", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "output_60fps.mp4"],
    ["python", "audit_final.py"]
  ],
  "return_files": ["output_60fps.mp4", "final_audit_12.jpg"]
}
```

Key protocol rules:

- **Binary files** (`.png`, `.jpg`, `.wav`, `.mp4`, `.blend`, `.ttf`): Must be wrapped as `{"base64": true, "content": "<b64>"}` inside `files`. Plain strings in `files` are written literally as UTF-8 text.
- **No shell chaining**: `local_gpu_worker.py` executes with `shell=False` and rejects `&&`, `|`, `;`, or non-whitelisted executables. Express every command as a separate list inside `steps`.
- **Progress bar**: Set `total_frames` accurately so the worker renders a live ETA bar in the user's terminal and writes `outbox/job_<name>_progress.json`.
- **Unique job filenames**: Never reuse a `job_<name>.json` filename that already ran; increment or suffix (`_preflight2`, `_full`) so the worker immediately detects the new file.

## Step 3: Two-Stage Render & QA Workflow

1. **12-Frame Preflight First (~15-25s on RTX 4060)**: Render 12 representative keyframes across the timeline and stitch a 4x3 contact sheet (`preflight_12.jpg`). Download it from `outbox` and visually inspect every frame before committing to a full render.
2. **Clean & Full Render**: Include a `clean_frames.py` step before `--mode full` whenever your render script skips existing frames, so stale preflight frames are never mixed into the final video.
3. **Final MP4 Audit**: Extract 12 audit frames directly from the encoded `.mp4` (`audit_final.py`) and run `ffprobe` to verify resolution, framerate, duration, and 48kHz audio. Download both the audit sheet and the `.mp4` from `outbox`, inspect the audit sheet visually, and deliver the verified output.

## Gotchas

- **Windows Blender relative output path trap**: When Blender runs headless (`blender -b -P script.py`) without a saved `.blend` file on Windows, relative `scene.render.filepath = "frames/f_0001.jpg"` resolves to `C:\frames\` instead of the current working directory. Always anchor all input/output paths inside Python scripts to `SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))` and pass `os.path.abspath(out_path)` to `scene.render.filepath`.
- **Google Drive 10 MB download limit**: Cloud download tools cap single-file downloads at 10 MB. Keep returned audit sheets (`~150 KB`) and final MP4s under 10 MB (for example `-crf 18` to `20`). If a high-bitrate master exceeds 10 MB, return both the master (for the user's Drive link) and a `<9 MB` preview copy or 12-frame audit sheet for cloud inspection.
- **Cycles OptiX denoiser fallback**: Always enable `OPTIX` compute device first and fall back to `CUDA` -> `CPU`, wrapping `scene.cycles.denoiser = "OPTIX"` in `try/except` with `OPENIMAGEDENOISE` fallback.
- **Zero-traffic or stalled sync**: If the local worker logs nothing after a job is pushed to `inbox`, ask the user to check Google Drive for Desktop sync status and proxy TUN/system mode.
- **Security hygiene**: Never hardcode a user's personal passphrase into scripts saved in skills or public repos; always pass `--secret` at runtime and confirm the passphrase in the active session.
