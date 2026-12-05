#!/usr/bin/env python3
"""Border flood-fill matte for pure-white-background anime sprites + pixel-exact solid silhouette."""
import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


def matte_sprite(input_path: Path, out_png: Path, sil_png: Path = None, sil_rgb=None, tol: int = 24):
    im = Image.open(input_path).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.int16)

    dist = np.max(255 - rgb, axis=2)
    is_bg_cand = dist < tol

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_bg_cand[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_bg_cand[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_cand[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_bg_cand[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(visited, 0, 255).astype(np.uint8)
    alpha_arr = np.array(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(radius=0.8)))
    alpha_arr[visited] = 0

    arr[:, :, 3] = alpha_arr
    out_png.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(out_png)
    print(f"Saved transparent sprite: {out_png} (fg={(alpha_arr > 128).mean():.1%})")

    if sil_png and sil_rgb:
        sil = np.zeros_like(arr)
        sil[:, :, 0], sil[:, :, 1], sil[:, :, 2] = sil_rgb
        sil[:, :, 3] = alpha_arr
        sil_png.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(sil).save(sil_png)
        print(f"Saved silhouette: {sil_png}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="White-background source image")
    parser.add_argument("--out-png", required=True, help="Output transparent PNG")
    parser.add_argument("--sil-png", default="", help="Optional output solid silhouette PNG")
    parser.add_argument("--sil-rgb", default="124,58,237", help="Silhouette R,G,B color")
    parser.add_argument("--tol", type=int, default=24, help="White distance tolerance (default 24)")
    args = parser.parse_args()

    sil_rgb = tuple(int(c.strip()) for c in args.sil_rgb.split(",")) if args.sil_png else None
    matte_sprite(
        Path(args.input),
        Path(args.out_png),
        Path(args.sil_png) if args.sil_png else None,
        sil_rgb,
        args.tol,
    )


if __name__ == "__main__":
    main()
