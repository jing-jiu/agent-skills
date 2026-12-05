#!/usr/bin/env python3
"""Generate a warm tactile parchment paper background (1280x720) for paper-editorial explainers."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, help="Output JPG/PNG path")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)
    w, h = args.width, args.height

    # Warm parchment base (#efe6d6)
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[:, :, 0] = 239.0
    base[:, :, 1] = 230.0
    base[:, :, 2] = 214.0

    # Multi-scale organic cloud / paper pulp mottling
    coarse = rng.normal(0, 1.0, (h // 16, w // 16)).astype(np.float32)
    coarse_img = Image.fromarray(((coarse * 35 + 128).clip(0, 255)).astype(np.uint8)).resize(
        (w, h), Image.Resampling.BICUBIC
    ).filter(ImageFilter.GaussianBlur(radius=18))
    coarse_arr = (np.array(coarse_img, dtype=np.float32) - 128.0) * 0.22

    # Fine paper fiber grain
    fine = rng.normal(0, 4.2, (h, w)).astype(np.float32)

    # Subtle warm vignette around edges
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w / 2.0) / (w / 2.0)
    ny = (yy - h / 2.0) / (h / 2.0)
    vig = np.clip((nx * nx + ny * ny) ** 1.15, 0, 1.5) * 14.0

    for c, tint in enumerate((1.0, 0.96, 0.88)):
        base[:, :, c] = base[:, :, c] + coarse_arr * tint + fine - vig * (1.0 + 0.15 * c)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(out_path, quality=92)
    print(f"Saved parchment background: {out_path} ({w}x{h})")


if __name__ == "__main__":
    main()
