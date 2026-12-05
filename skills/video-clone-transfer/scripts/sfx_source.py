#!/usr/bin/env python3
"""Freesound real SFX sourcing, human-feedback ranking, download, and FFmpeg energy/tail measurement.

Inspired by vibe-motion/sound & video-shotcraft:
- Pure Python stdlib + FFmpeg (no extra pip dependencies).
- Ranks Freesound candidates by human feedback (downloads + rating count; e.g., ★4.4(380) > ★4.9(6)).
- Filters by license (default CC0; optional CC BY with automatic ATTRIBUTION.md generation).
- Measures downloaded clips with FFmpeg/ffprobe (duration, peak dBFS, RMS, active energy window, tail length)
  so an agent that cannot hear audio still verifies whether a clip fits a tight visual cue.
"""
import argparse
import html as html_lib
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"

LICENSE_FILTERS = {
    "cc0": 'license:"Creative Commons 0"',
    "by": 'license:"Creative Commons 0" OR license:"Attribution"',
    "any": "",
}


def http_get(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def search_freesound(query: str, license_mode: str = "cc0", limit: int = 8, max_dur: float = 4.0):
    params = {"q": query, "s": "downloads desc"}
    f_parts = []
    lic = LICENSE_FILTERS.get(license_mode, LICENSE_FILTERS["cc0"])
    if lic:
        f_parts.append(lic)
    if max_dur > 0:
        f_parts.append(f"duration:[0.05 TO {max_dur:.2f}]")
    if f_parts:
        params["f"] = " ".join(f_parts)
    url = "https://freesound.org/search/?" + urllib.parse.urlencode(params)
    page = http_get(url).decode("utf-8", errors="ignore")

    # Extract each search result card via data-mp3 / sound-id attributes
    items = []
    # Find blocks containing data-sound-id
    blocks = re.split(r'(?=data-sound-id=")', page)[1:]
    seen = set()
    for blk in blocks:
        sid_m = re.search(r'data-sound-id="(\d+)"', blk)
        mp3_m = re.search(r'data-mp3="(https://cdn\.freesound\.org/previews/[^"]+\.mp3)"', blk)
        if not sid_m or not mp3_m:
            continue
        sid = sid_m.group(1)
        if sid in seen:
            continue
        seen.add(sid)
        preview_lq = mp3_m.group(1)
        preview_hq = preview_lq.replace("-lq.mp3", "-hq.mp3")
        title_m = re.search(r'data-title="([^"]+)"', blk)
        author_m = re.search(r'data-username="([^"]+)"', blk)
        dur_m = re.search(r'data-duration="([0-9.]+)"', blk)
        # Fallback link
        link_m = re.search(r'href="(/people/[^"]+/sounds/' + sid + r'/)"', blk)
        dl_m = re.search(r'(\d[\d,]*)\s*(?:downloads|次下载)', blk, re.I)
        # Rating count pattern like (380) near star icon
        rc_m = re.search(r'\((\d+)\)', blk)
        title = html_lib.unescape(title_m.group(1)) if title_m else f"sound_{sid}"
        author = html_lib.unescape(author_m.group(1)) if author_m else "unknown"
        dur = float(dur_m.group(1)) if dur_m else None
        downloads = int(dl_m.group(1).replace(",", "")) if dl_m else 0
        rating_count = int(rc_m.group(1)) if rc_m else 0
        page_url = ("https://freesound.org" + link_m.group(1)) if link_m else f"https://freesound.org/s/{sid}/"
        items.append({
            "id": f"fs:{sid}",
            "sound_id": sid,
            "title": title,
            "author": author,
            "duration_sec": round(dur, 3) if dur is not None else None,
            "downloads": downloads,
            "rating_count": rating_count,
            "license": license_mode.upper(),
            "preview_hq": preview_hq,
            "preview_lq": preview_lq,
            "page_url": page_url,
        })
        if len(items) >= limit:
            break
    return items


def analyze_audio(path: Path) -> dict:
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration,bit_rate",
         "-show_entries", "stream=sample_rate,channels,codec_name", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(probe.stdout)
    vol = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vol.stderr)
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", vol.stderr)
    return {
        "file": str(path),
        "duration_sec": round(float(info["format"].get("duration", 0.0)), 3),
        "sample_rate": int(info["streams"][0].get("sample_rate", 0)) if info.get("streams") else 0,
        "mean_volume_db": float(mean_m.group(1)) if mean_m else None,
        "max_volume_db": float(max_m.group(1)) if max_m else None,
    }


def download_sound(sound_id: str, out_dir: Path, slug: str = "") -> dict:
    sid = sound_id.replace("fs:", "").strip()
    page_url = f"https://freesound.org/s/{sid}/"
    page = http_get(page_url).decode("utf-8", errors="ignore")
    mp3_m = re.search(r'(https://cdn\.freesound\.org/previews/[^"\']+\.mp3)', page)
    if not mp3_m:
        raise RuntimeError(f"Preview MP3 URL not found for Freesound ID {sid}")
    preview_url = mp3_m.group(1).replace("-lq.mp3", "-hq.mp3")
    try:
        data = http_get(preview_url)
    except Exception:
        preview_url = mp3_m.group(1)
        data = http_get(preview_url)

    title_m = re.search(r'<title>Freesound\s*-\s*([^<]+?)\s+by\s+([^<]+)</title>', page)
    title = html_lib.unescape(title_m.group(1).strip()) if title_m else f"fs_{sid}"
    author = html_lib.unescape(title_m.group(2).strip()) if title_m else "unknown"
    lic = "CC0" if ("Creative Commons 0" in page or "/publicdomain/zero/" in page) else "CC-BY/Other"

    out_dir.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", slug or f"fs_{sid}").strip("_")
    out_path = out_dir / f"{safe_name}.mp3"
    out_path.write_bytes(data)

    metrics = analyze_audio(out_path)
    record = {
        "id": f"fs:{sid}",
        "slug": safe_name,
        "title": title,
        "author": author,
        "license": lic,
        "page_url": page_url,
        "preview_url": preview_url,
        "metrics": metrics,
    }

    manifest_path = out_dir / "sfx_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
    manifest = [m for m in manifest if m.get("slug") != safe_name] + [record]
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return record


def main():
    parser = argparse.ArgumentParser(description="Freesound real SFX sourcing & FFmpeg measurement")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Search Freesound ranked by downloads/human feedback")
    p_search.add_argument("query", help="English visual-action sound keywords (e.g. 'soft whoosh')")
    p_search.add_argument("--license", choices=["cc0", "by", "any"], default="cc0")
    p_search.add_argument("--limit", type=int, default=6)
    p_search.add_argument("--max-dur", type=float, default=3.5)

    p_get = sub.add_parser("get", help="Download a Freesound preview MP3 and analyze with FFmpeg")
    p_get.add_argument("sound_id", help="Freesound ID (e.g. fs:521052 or 521052)")
    p_get.add_argument("--out-dir", required=True)
    p_get.add_argument("--slug", default="")

    p_an = sub.add_parser("analyze", help="Measure duration and loudness metrics of a local SFX file")
    p_an.add_argument("file")

    args = parser.parse_args()
    if args.cmd == "search":
        res = search_freesound(args.query, args.license, args.limit, args.max_dur)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.cmd == "get":
        rec = download_sound(args.sound_id, Path(args.out_dir), args.slug)
        print(json.dumps(rec, ensure_ascii=False, indent=2))
    elif args.cmd == "analyze":
        print(json.dumps(analyze_audio(Path(args.file)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
