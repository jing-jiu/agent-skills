#!/usr/bin/env python3
"""Build an 8-timestamp Left=Reference vs Right=Output side-by-side comparison grid."""
import argparse
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", required=True, help="Reference video path")
    parser.add_argument("--clone", required=True, help="Rendered output video path")
    parser.add_argument("--ref-offset", type=float, default=0.0, help="Seconds offset in reference video")
    parser.add_argument("--timestamps", required=True, help="Comma-separated clone timestamps in seconds")
    parser.add_argument("--out", required=True, help="Output comparison JPG path")
    args = parser.parse_args()

    timestamps = [float(x.strip()) for x in args.timestamps.split(",") if x.strip()]
    tmp_dir = Path(args.out).parent / "_compare_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    cell_w, cell_h, hdr = 640, 360, 34
    grid = Image.new("RGB", (cell_w * 2, (cell_h + hdr) * len(timestamps)), (16, 16, 22))
    draw = ImageDraw.Draw(grid)

    for idx, ts in enumerate(timestamps):
        ref_ts = ts + args.ref_offset
        ref_img = tmp_dir / f"ref_{idx}.jpg"
        clone_img = tmp_dir / f"clone_{idx}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ref_ts:.2f}", "-i", args.ref, "-vframes", "1", "-vf", f"scale={cell_w}:{cell_h}", str(ref_img)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", args.clone, "-vframes", "1", "-vf", f"scale={cell_w}:{cell_h}", str(clone_img)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

        y = idx * (cell_h + hdr)
        draw.rectangle([0, y, cell_w * 2, y + hdr], fill=(24, 24, 34))
        draw.text((16, y + 9), f"REFERENCE @ {ref_ts:.1f}s", fill=(180, 220, 255))
        draw.text((cell_w + 16, y + 9), f"OUTPUT @ {ts:.1f}s", fill=(255, 190, 230))
        grid.paste(Image.open(ref_img), (0, y + hdr))
        grid.paste(Image.open(clone_img), (cell_w, y + hdr))

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    grid.save(args.out, quality=88)
    print(f"Saved comparison grid: {args.out}")


if __name__ == "__main__":
    main()
