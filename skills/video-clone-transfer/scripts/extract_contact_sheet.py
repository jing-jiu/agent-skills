#!/usr/bin/env python3
"""Extract a 2fps forensic contact sheet and exact audio slice from a reference MV."""
import argparse
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True, help="Path to reference video")
    parser.add_argument("--start", type=float, default=0.0, help="Start time in seconds")
    parser.add_argument("--duration", type=float, default=15.0, help="Duration in seconds")
    parser.add_argument("--fps", type=float, default=2.0, help="Sampling fps (default 2)")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--audio-out", default="", help="Optional WAV path for sliced audio")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    # Probe native video specs
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-show_entries", "stream=codec_name,width,height,r_frame_rate",
            "-of", "compact", args.video,
        ],
        capture_output=True, text=True, check=True,
    )
    print("FFPROBE:\n" + probe.stdout.strip())

    # Optional audio slice
    if args.audio_out:
        Path(args.audio_out).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-ss", str(args.start), "-t", str(args.duration),
                "-i", args.video, "-vn", "-acodec", "pcm_s16le", "-ar", "48000", "-ac", "2",
                args.audio_out,
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        print(f"Saved sliced audio: {args.audio_out}")

    # Extract frames
    for old in frames_dir.glob("f_*.jpg"):
        old.unlink()
    subprocess.run(
        [
            "ffmpeg", "-y", "-ss", str(args.start), "-t", str(args.duration),
            "-i", args.video, "-vf", f"fps={args.fps},scale=320:180",
            str(frames_dir / "f_%03d.jpg"),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    frames = sorted(frames_dir.glob("f_*.jpg"))
    cols = 4
    w, h, hdr = 320, 180, 22
    chunk = 20

    for sheet_idx in range(0, len(frames), chunk):
        sub = frames[sheet_idx : sheet_idx + chunk]
        rows = (len(sub) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * w, rows * (h + hdr)), (18, 18, 24))
        draw = ImageDraw.Draw(sheet)
        for i, fp in enumerate(sub):
            r, c = divmod(i, cols)
            x, y = c * w, r * (h + hdr)
            t = args.start + (sheet_idx + i) / args.fps
            draw.rectangle([x, y, x + w, y + hdr], fill=(28, 28, 38))
            draw.text((x + 8, y + 4), f"t = {t:05.1f}s", fill=(220, 230, 255))
            sheet.paste(Image.open(fp), (x, y + hdr))
        out_jpg = out_dir / f"contact_sheet_{sheet_idx // chunk + 1}.jpg"
        sheet.save(out_jpg, quality=88)
        print(f"Saved {out_jpg} ({len(sub)} frames)")


if __name__ == "__main__":
    main()
