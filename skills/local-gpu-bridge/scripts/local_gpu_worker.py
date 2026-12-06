#!/usr/bin/env python3
"""
Gemini <-> Local PC Secure Google Drive GPU Worker (Windows & macOS)
Zero third-party dependencies (Python 3.8+ stdlib only).

Features:
  1. Auto-detects Google Drive for Desktop bridge folder (Windows & macOS)
  2. Auto-detects local Blender & FFmpeg installations
  3. 3-layer security:
     - Strict sandboxed work directory (blocks path traversal)
     - Strict executable whitelist (shell=False, no shell injection)
     - Optional shared secret passphrase (--secret / GEMINI_WORKER_SECRET)
  4. Real-time streaming progress bar + ETA for Blender & FFmpeg
"""

import argparse
import base64
import glob
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Optional, Tuple

# Only these executables may be launched by remote jobs
ALLOWED_BINS = {
    "blender",
    "python",
    "python3",
    "ffmpeg",
    "ffprobe",
    "nvidia-smi",
}

FORBIDDEN_SHELL_TOKENS = {"&&", "||", ";", "|", "`", "$(", ">", "<", ">>"}


def detect_bridge_dir(override: Optional[str] = None) -> Path:
    if override:
        return Path(override).expanduser().resolve()

    candidates: List[Path] = []
    system = platform.system()

    if system == "Windows":
        for drive_letter in "GHIJDEF":
            for name in ("My Drive", "我的云端硬盘", "我的雲端硬碟"):
                candidates.append(Path(f"{drive_letter}:\\{name}\\VisualPoetry_Bridge"))
        home = Path.home()
        for name in ("My Drive", "我的云端硬盘"):
            candidates.append(home / "Google Drive" / name / "VisualPoetry_Bridge")
    elif system == "Darwin":
        cloud_root = Path.home() / "Library" / "CloudStorage"
        if cloud_root.exists():
            for gd in sorted(cloud_root.glob("GoogleDrive-*")):
                for name in ("My Drive", "我的云端硬盘", "我的雲端硬碟"):
                    candidates.append(gd / name / "VisualPoetry_Bridge")
    else:
        candidates.append(Path("/content/drive/MyDrive/VisualPoetry_Bridge"))

    for c in candidates:
        if c.exists():
            return c.resolve()

    # Fallback: if Drive root exists, create VisualPoetry_Bridge inside it
    for c in candidates:
        if c.parent.exists():
            c.mkdir(parents=True, exist_ok=True)
            return c.resolve()

    raise FileNotFoundError(
        "未自动检测到 Google Drive 桌面版目录。请先安装并登录 Google Drive 桌面版，"
        "或通过 --bridge 参数手动指定 VisualPoetry_Bridge 路径。"
    )


def find_executable(bin_name: str) -> Optional[str]:
    """Resolve whitelisted executable across PATH + common Windows/macOS install locations."""
    if bin_name in ("python", "python3"):
        return sys.executable

    found = shutil.which(bin_name)
    if found:
        return found

    system = platform.system()
    if bin_name == "blender":
        if system == "Windows":
            patterns = [
                r"D:\Program Files\Blender Foundation\Blender *\blender.exe",
                r"D:\Blender*\blender.exe",
                r"D:\tools\Blender*\blender.exe",
                r"D:\tools\blender.exe",
                r"D:\Soft*\Blender*\blender.exe",
                r"C:\Program Files\Blender Foundation\Blender *\blender.exe",
            ]
            matches = []
            for pat in patterns:
                matches.extend(glob.glob(pat))
            matches = sorted(set(matches), reverse=True)
            if matches:
                return matches[0]
        elif system == "Darwin":
            mac_bin = "/Applications/Blender.app/Contents/MacOS/Blender"
            if os.path.exists(mac_bin):
                return mac_bin
    return None


def validate_and_resolve_step(argv: List[str]) -> Tuple[List[str], str]:
    """Enforce executable whitelist and block shell metacharacters."""
    if not argv or not isinstance(argv, list):
        raise ValueError("Empty or invalid command step")

    raw_bin = str(argv[0]).strip()
    base_bin = Path(raw_bin).name.lower()
    if base_bin.endswith(".exe"):
        base_bin = base_bin[:-4]

    if base_bin not in ALLOWED_BINS:
        raise PermissionError(f"安全拦截：不允许执行白名单之外的程序 '{raw_bin}'（仅允许 {sorted(ALLOWED_BINS)}）")

    for tok in argv[1:]:
        s_tok = str(tok)
        if s_tok in FORBIDDEN_SHELL_TOKENS:
            raise PermissionError(f"安全拦截：检测到禁止的 Shell 控制符 '{s_tok}'")

    resolved = find_executable(base_bin)
    if not resolved:
        raise FileNotFoundError(f"本机未找到可执行程序 '{base_bin}'，请确认已安装并加入 PATH。")

    return [resolved] + [str(a) for a in argv[1:]], base_bin


def parse_steps(spec: dict) -> List[List[str]]:
    """Support structured 'steps' list (preferred) or single safe 'cmd' string."""
    if "steps" in spec and spec["steps"]:
        return spec["steps"]
    cmd = spec.get("cmd", "").strip()
    if not cmd:
        raise ValueError("任务缺少 steps 或 cmd")
    for bad in ("&&", "||", ";", "|", "`", "$("):
        if bad in cmd:
            raise PermissionError(
                f"安全拦截：本地模式禁止在 cmd 中拼接 '{bad}'，请改用结构化 steps 数组。"
            )
    return [shlex.split(cmd, posix=(platform.system() != "Windows"))]


def render_progress_bar(done: int, total: int, elapsed: float, width: int = 24) -> str:
    pct = min(1.0, max(0.0, done / max(1, total)))
    filled = int(round(pct * width))
    bar = "█" * filled + "░" * (width - filled)
    eta_str = "--:--"
    if done > 0 and pct < 1.0:
        eta = elapsed * (1.0 - pct) / pct
        eta_str = f"{int(eta // 60)}m{int(eta % 60):02d}s"
    elif pct >= 1.0:
        eta_str = "0m00s"
    el_str = f"{int(elapsed // 60)}m{int(elapsed % 60):02d}s"
    return f"[{bar}] {pct*100:5.1f}% | {done}/{total} | 已耗时 {el_str} | 预计剩余 {eta_str}"


def run_step_streaming(
    argv: List[str],
    cwd: Path,
    total_frames: Optional[int] = None,
    progress_cb=None,
) -> Tuple[int, List[str]]:
    """Run a whitelisted executable with shell=False and live progress bar."""
    proc = subprocess.Popen(
        argv,
        shell=False,
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )

    log_lines: List[str] = []
    t0 = time.time()
    frames_done = 0
    last_cb = 0.0

    re_blender_saved = re.compile(r"Saved:\s*'.*?(\d+)\.(?:jpg|png)'", re.IGNORECASE)
    re_ffmpeg_frame = re.compile(r"frame=\s*(\d+)")
    re_custom_frame = re.compile(r"(?:Frame|Rendered)\s+(\d+)(?:/(\d+))?", re.IGNORECASE)

    assert proc.stdout is not None
    for raw_line in proc.stdout:
        line = raw_line.rstrip("\r\n")
        if not line:
            continue
        log_lines.append(line)
        if len(log_lines) > 400:
            log_lines = log_lines[-200:]

        updated = False
        m1 = re_blender_saved.search(line)
        m2 = re_ffmpeg_frame.search(line)
        m3 = re_custom_frame.search(line)

        if m1:
            frames_done += 1
            updated = True
        elif m2:
            frames_done = int(m2.group(1))
            updated = True
        elif m3:
            frames_done = max(frames_done, int(m3.group(1)))
            if m3.group(2) and not total_frames:
                total_frames = int(m3.group(2))
            updated = True

        if updated and total_frames:
            elapsed = time.time() - t0
            bar = render_progress_bar(frames_done, total_frames, elapsed)
            sys.stdout.write("\r  ⏳ " + bar + "   ")
            sys.stdout.flush()
            if progress_cb and (time.time() - last_cb >= 15.0):
                last_cb = time.time()
                progress_cb(frames_done, total_frames, round(elapsed, 1))
        elif any(k in line for k in ("Error", "Traceback", "Cycles", "Saved ", "✅", "===")):
            sys.stdout.write(f"\n  {line}\n")
            sys.stdout.flush()

    rc = proc.wait()
    if total_frames and frames_done > 0:
        sys.stdout.write("\n")
        sys.stdout.flush()
    return rc, log_lines[-80:]


def main():
    parser = argparse.ArgumentParser(description="Gemini Local PC Secure Google Drive GPU Worker")
    parser.add_argument("--bridge", default=None, help="手动指定 VisualPoetry_Bridge 目录路径")
    parser.add_argument(
        "--work-dir",
        default=str(Path.home() / "Gemini_Local_Work"),
        help="本地隔离工作目录（默认 ~/Gemini_Local_Work）",
    )
    parser.add_argument(
        "--secret",
        default=os.environ.get("GEMINI_WORKER_SECRET", ""),
        help="可选任务口令（设置后仅执行携带相同 secret 字段的任务）",
    )
    parser.add_argument("--interval", type=float, default=2.0, help="轮询间隔秒数（默认 2 秒）")
    args = parser.parse_args()

    bridge = detect_bridge_dir(args.bridge)
    inbox = bridge / "inbox"
    outbox = bridge / "outbox"
    work_root = Path(args.work_dir).expanduser().resolve()
    for d in (inbox, outbox, work_root):
        d.mkdir(parents=True, exist_ok=True)

    print("=" * 68)
    print("🚀 Gemini 本地安全 GPU 渲染桥已启动")
    print(f"📂 云端通信目录 : {bridge}")
    print(f"🛡️ 本地隔离沙盒 : {work_root}")
    print(f"✅ 允许命令白名单: {', '.join(sorted(ALLOWED_BINS))}")
    print(f"🔑 口令校验     : {'已开启' if args.secret else '未设置（可用 --secret 开启）'}")
    bl_bin = find_executable("blender")
    ff_bin = find_executable("ffmpeg")
    for b in (bl_bin, ff_bin):
        if b:
            b_dir = str(Path(b).parent)
            if b_dir not in os.environ.get("PATH", ""):
                os.environ["PATH"] = b_dir + os.pathsep + os.environ.get("PATH", "")
    print(f"🎨 检测到 Blender: {bl_bin or '未安装（可稍后安装）'}")
    print(f"🎬 检测到 FFmpeg : {ff_bin or '未安装（可稍后安装）'}")
    print("=" * 68)
    print("正在监听 inbox ...（按 Ctrl+C 安全退出）\n", flush=True)

    seen = set()
    try:
        while True:
            for jp in sorted(inbox.glob("job_*.json")):
                if jp.name in seen:
                    continue
                res_path = outbox / f"{jp.stem}_result.json"
                if res_path.exists():
                    seen.add(jp.name)
                    continue
                seen.add(jp.name)

                print(f"\n📥 收到新任务: {jp.name}", flush=True)
                t0 = time.time()
                try:
                    spec = json.loads(jp.read_text(encoding="utf-8"))

                    # Layer 1: Optional secret check
                    if args.secret and spec.get("secret") != args.secret:
                        raise PermissionError("安全拦截：任务缺少正确的本地口令 secret")

                    # Layer 2: Safe job_id & strict work_root sandbox
                    raw_id = str(spec.get("job_id", jp.stem))
                    job_id = "".join(c for c in raw_id if c.isalnum() or c in "-_")
                    if not job_id:
                        raise ValueError("无效的 job_id")
                    jdir = (work_root / job_id).resolve()
                    if not str(jdir).startswith(str(work_root)):
                        raise PermissionError("安全拦截：检测到非法工作目录路径")
                    jdir.mkdir(parents=True, exist_ok=True)

                    # Materialize uploaded files safely inside jdir
                    for fname, fval in spec.get("files", {}).items():
                        dst = (jdir / fname).resolve()
                        if not str(dst).startswith(str(jdir)):
                            raise PermissionError(f"安全拦截：文件越界写入被阻止 ({fname})")
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        if isinstance(fval, dict) and fval.get("base64"):
                            dst.write_bytes(base64.b64decode(fval["content"]))
                        else:
                            dst.write_text(str(fval), encoding="utf-8")

                    # Layer 3: Whitelist validation & sequential execution
                    steps = parse_steps(spec)
                    total_frames = spec.get("total_frames")
                    all_logs: List[str] = []
                    exit_code = 0

                    def write_progress(done_n: int, tot_n: int, el_s: float):
                        prog_p = outbox / f"{jp.stem}_progress.json"
                        prog_p.write_text(
                            json.dumps(
                                {
                                    "job_id": job_id,
                                    "done": done_n,
                                    "total": tot_n,
                                    "percent": round(100.0 * done_n / max(1, tot_n), 1),
                                    "elapsed_sec": el_s,
                                },
                                ensure_ascii=False,
                            ),
                            encoding="utf-8",
                        )

                    for s_idx, raw_step in enumerate(steps, 1):
                        resolved_argv, bin_name = validate_and_resolve_step(raw_step)
                        print(f"▶ 步骤 {s_idx}/{len(steps)} [{bin_name}]: {' '.join(raw_step[:6])}", flush=True)
                        rc, tail = run_step_streaming(
                            resolved_argv,
                            cwd=jdir,
                            total_frames=total_frames,
                            progress_cb=write_progress,
                        )
                        all_logs.extend(tail)
                        exit_code = rc
                        if rc != 0:
                            break

                    returned = []
                    for rf in spec.get("return_files", []):
                        src_f = (jdir / rf).resolve()
                        if str(src_f).startswith(str(jdir)) and src_f.is_file():
                            out_name = f"job_{job_id}_{src_f.name}"
                            shutil.copy2(src_f, outbox / out_name)
                            returned.append(out_name)

                    res = {
                        "job_id": job_id,
                        "host": platform.node(),
                        "status": "done" if exit_code == 0 else "error",
                        "exit_code": exit_code,
                        "elapsed_sec": round(time.time() - t0, 1),
                        "returned_files": returned,
                        "log_tail": "\n".join(all_logs[-80:]),
                    }
                except Exception as exc:
                    res = {
                        "job_id": jp.stem,
                        "status": "error",
                        "elapsed_sec": round(time.time() - t0, 1),
                        "error": str(exc),
                    }
                    print(f"❌ 任务异常: {exc}", flush=True)

                res_path.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
                print(
                    f"✅ 任务结束: {jp.name} -> status={res.get('status')} "
                    f"(耗时 {res.get('elapsed_sec', 0)}s)",
                    flush=True,
                )
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n🛑 已安全停止本地 GPU 监听桥。")


if __name__ == "__main__":
    main()
