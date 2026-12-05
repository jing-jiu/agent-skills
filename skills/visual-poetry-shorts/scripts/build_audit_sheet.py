#!/usr/bin/env python3
"""Build a 12-frame pre-flight or final audit contact sheet (or side-by-side compare grid)."""

import argparse
import glob
import os
import subprocess
import tempfile
from PIL import Image, ImageDraw


def probe_duration(video_path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            video_path,
        ],
        text=True,
    ).strip()
    return float(out)


def extract_frame(video_path: str, ts: float, out_jpg: str):
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", video_path, "-frames:v", "1", "-q:v", "2", out_jpg],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )


def annotate(im: Image.Image, label: str, size=(270, 360)) -> Image.Image:
    im = im.convert("RGB").resize(size, Image.LANCZOS)
    draw = ImageDraw.Draw(im)
    draw.rectangle([6, 6, 10 + len(label) * 7, 28], fill=(0, 0, 0))
    draw.text((12, 10), label, fill=(255, 255, 255))
    return im


def build_from_video(video_path: str, out_path: str, count: int = 12):
    dur = probe_duration(video_path)
    ts_list = [round(0.05 + i * (dur - 0.25) / (count - 1), 2) for i in range(count)]
    imgs = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, ts in enumerate(ts_list):
            p = os.path.join(tmp, f"f_{i:02d}.jpg")
            extract_frame(video_path, ts, p)
            imgs.append(annotate(Image.open(p), f"t={ts:05.2f}s"))
    save_grid(imgs, cols=4, out_path=out_path)


def build_from_frames(frames_dir: str, fps: float, out_path: str, count: int = 12):
    files = sorted(glob.glob(os.path.join(frames_dir, "*.jpg")) + glob.glob(os.path.join(frames_dir, "*.png")))
    if not files:
        raise SystemExit(f"No frames found in {frames_dir}")
    idxs = [int(round(i * (len(files) - 1) / (count - 1))) for i in range(count)]
    imgs = [annotate(Image.open(files[idx]), f"f={idx} ({idx/fps:.2f}s)") for idx in idxs]
    save_grid(imgs, cols=4, out_path=out_path)


def build_compare(ref_video: str, clone_video: str, out_path: str, count: int = 12):
    dur = min(probe_duration(ref_video), probe_duration(clone_video))
    ts_list = [round(0.05 + i * (dur - 0.25) / (count - 1), 2) for i in range(count)]
    pairs = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, ts in enumerate(ts_list):
            pr = os.path.join(tmp, f"r_{i:02d}.jpg")
            pc = os.path.join(tmp, f"c_{i:02d}.jpg")
            extract_frame(ref_video, ts, pr)
            extract_frame(clone_video, ts, pc)
            im_r = annotate(Image.open(pr), f"REF {ts:05.2f}s", (240, 320))
            im_c = annotate(Image.open(pc), f"NEW {ts:05.2f}s", (240, 320))
            pair = Image.new("RGB", (484, 320), (30, 30, 30))
            pair.paste(im_r, (0, 0))
            pair.paste(im_c, (244, 0))
            pairs.append(pair)
    save_grid(pairs, cols=3, out_path=out_path)


def save_grid(imgs, cols: int, out_path: str):
    w, h = imgs[0].size
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), (20, 20, 20))
    for i, im in enumerate(imgs):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path)
    print(f"Saved audit sheet ({cols}x{rows}) -> {out_path}")


def main():
    p = argparse.ArgumentParser(description="Build 12-frame audit or side-by-side compare contact sheet.")
    p.add_argument("--video", help="Rendered MP4 path for 12-frame audit")
    p.add_argument("--frames-dir", help="Rendered frames directory for pre-flight audit")
    p.add_argument("--fps", type=float, default=60.0)
    p.add_argument("--ref", help="Reference MP4 for side-by-side compare")
    p.add_argument("--clone", help="Clone MP4 for side-by-side compare")
    p.add_argument("--out", required=True)
    args = p.parse_args()

    if args.ref and args.clone:
        build_compare(args.ref, args.clone, args.out)
    elif args.video:
        build_from_video(args.video, args.out)
    elif args.frames_dir:
        build_from_frames(args.frames_dir, args.fps, args.out)
    else:
        raise SystemExit("Specify --video, --frames-dir, or --ref + --clone")


if __name__ == "__main__":
    main()
