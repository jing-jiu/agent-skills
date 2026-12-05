#!/usr/bin/env python3
"""10ms Acoustic Cross-Correlation Aligner (Dry Voice Clauses -> Mastered WAV).

Eliminates 2-4s linear character-ratio drift after pause-tightening or BGM mixing:
1. Detects natural punctuation-aligned speech segments in zero-BGM dry chapter MP3/WAVs.
2. Runs 300-3400Hz speech-band RMS envelope cross-correlation against the mastered WAV
   at 10ms precision (typically 0.96-0.99 correlation).
3. Exports clauses_exact.json (single source of truth for visual cues + Foley SFX)
   and timings_synced.json (subtitles with 40ms lead-in so text hits full opacity on syllable 1).
"""
import argparse
import json
import re
import subprocess
from pathlib import Path
import numpy as np
from scipy.signal import butter, filtfilt


def load_speech_env(path: str, sr: int = 16000, ss: float = None, dur: float = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None:
        cmd += ["-ss", str(ss)]
    if dur is not None:
        cmd += ["-t", str(dur)]
    cmd += ["-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    x = np.frombuffer(raw, dtype=np.float32)
    b, a = butter(4, [300 / (sr / 2), 3400 / (sr / 2)], btype="band")
    x = filtfilt(b, a, x)
    hop = int(sr * 0.01)  # 10ms
    win = int(sr * 0.025)
    cs = np.cumsum(np.insert(x ** 2, 0, 0))
    return np.sqrt(np.maximum((cs[win:] - cs[:-win]) / win, 0))[::hop]


def split_dry_segments(env_r: np.ndarray, n_clauses: int):
    thr = np.percentile(env_r, 60) * 0.08
    quiet = env_r < thr
    pauses = []
    in_q, qs = False, 0
    for i, q in enumerate(quiet):
        if q and not in_q:
            in_q, qs = True, i
        elif not q and in_q:
            in_q = False
            if i - qs >= 15:
                pauses.append((qs, i, i - qs))
    nz = np.where(env_r >= thr)[0]
    if len(nz) == 0:
        return [(0, len(env_r) - 1)]
    # Pick top (n_clauses - 1) longest internal pauses
    internal = [p for p in pauses if p[0] > nz[0] + 10 and p[1] < nz[-1] - 10]
    chosen = sorted(sorted(internal, key=lambda p: -p[2])[: max(0, n_clauses - 1)], key=lambda p: p[0])
    starts = [int(nz[0])] + [p[1] for p in chosen]
    ends = [p[0] for p in chosen] + [int(nz[-1])]
    return list(zip(starts, ends))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--beats-json", required=True, help="Script beats JSON ([{id, text, ...}])")
    parser.add_argument("--timings-json", required=True, help="Existing timings.json with chapter windows")
    parser.add_argument("--dry-dir", required=True, help="Directory containing clean per-chapter <id>.mp3/wav")
    parser.add_argument("--master-wav", required=True, help="Mastered audio WAV")
    parser.add_argument("--out-synced", required=True, help="Output timings_synced.json path")
    parser.add_argument("--out-clauses", default="", help="Optional output clauses_exact.json path")
    parser.add_argument("--lead-sec", type=float, default=0.04, help="Subtitle lead-in before speech onset (s)")
    args = parser.parse_args()

    beats = json.loads(Path(args.beats_json).read_text(encoding="utf-8"))
    base = json.loads(Path(args.timings_json).read_text(encoding="utf-8"))
    dry_dir = Path(args.dry_dir)

    all_clauses = []
    subs_out = []

    for b, ch in zip(beats, base["chapters"]):
        cid = b["id"]
        dry_path = dry_dir / f"{cid}.wav"
        if not dry_path.exists():
            dry_path = dry_dir / f"{cid}.mp3"
        v_start, v_end = ch["voiceStart"], ch["voiceEnd"]
        env_r = load_speech_env(str(dry_path))
        env_m = load_speech_env(args.master_wav, ss=v_start, dur=v_end - v_start + 0.15)

        clauses = [c.strip() for c in re.split(r"[，。；：、！？]", b["text"]) if c.strip()]
        segs = split_dry_segments(env_r, len(clauses))

        search_start = 0
        ch_items = []
        for idx, ((s, e), txt) in enumerate(zip(segs, clauses)):
            seg = env_r[s:e]
            best_c, best_pos, best_sc = -1.0, search_start, 0.85
            for sc in (0.78, 0.80, 0.82, 0.84, 0.86, 0.88, 0.92, 0.96, 1.00):
                L = max(10, int(round(len(seg) * sc)))
                seg_rs = np.interp(np.linspace(0, len(seg) - 1, L), np.arange(len(seg)), seg)
                seg_n = seg_rs - seg_rs.mean()
                seg_norm = np.linalg.norm(seg_n) + 1e-8
                lo = max(0, search_start - 15)
                hi = min(len(env_m) - L, search_start + 260)
                if hi <= lo:
                    continue
                for pos in range(lo, hi):
                    w = env_m[pos : pos + L]
                    wn = w - w.mean()
                    c = float(np.dot(seg_n, wn) / (seg_norm * (np.linalg.norm(wn) + 1e-8)))
                    if c > best_c:
                        best_c, best_pos, best_sc = c, pos, sc
            abs_s = round(v_start + best_pos * 0.01, 3)
            abs_e = round(v_start + (best_pos + len(seg) * best_sc) * 0.01, 3)
            ch_items.append({
                "chapter": cid,
                "idx": idx + 1,
                "start": abs_s,
                "end": abs_e,
                "relStart": round(abs_s - ch["start"], 3),
                "relEnd": round(abs_e - ch["start"], 3),
                "corr": round(best_c, 4),
                "text": txt,
            })
            search_start = int(best_pos + len(seg) * best_sc)

        all_clauses.extend(ch_items)
        for k, item in enumerate(ch_items):
            st = max(ch["start"], round(item["start"] - args.lead_sec, 3))
            if k + 1 < len(ch_items):
                en = round(ch_items[k + 1]["start"] - 0.06, 3)
            else:
                en = round(min(v_end + 0.15, item["end"] + 0.25), 3)
            subs_out.append({"start": st, "end": max(st + 0.2, en), "zh": item["text"], "chapter": cid})

    out = dict(base)
    out["subs"] = subs_out
    Path(args.out_synced).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.out_clauses:
        Path(args.out_clauses).write_text(json.dumps(all_clauses, ensure_ascii=False, indent=2), encoding="utf-8")
    mean_c = float(np.mean([x["corr"] for x in all_clauses])) if all_clauses else 0.0
    print(f"Synced {len(subs_out)} clauses -> {args.out_synced} (mean corr={mean_c:.3f})")


if __name__ == "__main__":
    main()
