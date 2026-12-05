#!/usr/bin/env python3
"""Audio-first voiceover + acoustic pause tightening + upbeat 114 BPM tech BGM + micro-SFX + -14 LUFS master.

Supports:
1. Reusing cached dry per-beat/per-chapter audio via --dry-dir (zero extra TTS cost!).
2. Synthesizing fresh dry tracks via Breeze TTS (--provider breeze, uses BREEZE_API_KEY env var)
   or edge-tts (--provider edge, default zh-CN-YunxiNeural).
3. Automatic acoustic silence-valley tightening (removes sluggish 0.6-1.2s dead air at 1.0x speed).
4. Energetic 114 BPM upbeat tech / nu-disco BGM with smooth voiceover sidechain ducking (--bgm upbeat)
   or calm editorial Rhodes bed (--bgm calm), plus synced micro-SFX and FFmpeg -14 LUFS mastering.
"""
import argparse
import asyncio
import json
import math
import os
import ssl
import subprocess
import urllib.request
import wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, lfilter

SR = 44100


async def _synth_edge(text: str, out_mp3: str, voice: str, rate: str):
    import aiohttp
    import edge_tts

    ca_bundle = "/etc/ssl/certs/ca-certificates.crt"
    if os.path.exists(ca_bundle):
        orig_ws = aiohttp.ClientSession.ws_connect
        sys_ssl = ssl.create_default_context(cafile=ca_bundle)

        def patched_ws(self, *args, **kwargs):
            kwargs["ssl"] = sys_ssl
            return orig_ws(self, *args, **kwargs)

        aiohttp.ClientSession.ws_connect = patched_ws

    comm = edge_tts.Communicate(text, voice=voice, rate=rate)
    await comm.save(out_mp3)


def _synth_breeze(text: str, out_mp3: str, voice_id: str, speed: float, guidance: float, instructions: str):
    api_key = os.environ.get("BREEZE_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("BREEZE_API_KEY env var is not set")
    url = f"https://api.breeze.blue/v1/text-to-speech/{voice_id}?output_format=mp3"
    payload = json.dumps({
        "text": text,
        "model_id": "breeze-tts-2",
        "language_code": "zh",
        "instructions": instructions,
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        Path(out_mp3).write_bytes(resp.read())


def _synth_gtts(text: str, out_mp3: str, lang: str = "zh-CN"):
    from gtts import gTTS
    gTTS(text=text, lang=lang).save(out_mp3)


def decode_to_mono_f32(path: str, sr: int = SR, gtts_tempo: float = 1.0) -> np.ndarray:
    tmp_wav = str(path) + ".tmp44k.wav"
    af = []
    if gtts_tempo != 1.0:
        af.append(f"atempo={gtts_tempo:.2f}")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(path), "-ar", str(sr), "-ac", "1"]
    if af:
        cmd += ["-af", ",".join(af)]
    cmd.append(tmp_wav)
    subprocess.run(cmd, check=True)
    with wave.open(tmp_wav, "rb") as wf:
        arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    os.remove(tmp_wav)
    return arr


def tighten_pauses(audio: np.ndarray, sr: int = SR, thresh_db: float = -40.0,
                   min_gap: float = 0.22, clause_cap: float = 0.13,
                   sent_cap: float = 0.20, sent_thresh: float = 0.50):
    """Trim dead silences cleanly at 1.0x speed and return (audio, gap_markers)."""
    hop = int(sr * 0.01)
    n = len(audio) // hop
    if n < 5:
        return audio, []
    rms = np.sqrt(np.mean(audio[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20.0 * np.log10(rms)
    silent = db < thresh_db
    speech_idx = np.where(~silent)[0]
    if len(speech_idx) == 0:
        return audio, []
    lead = max(0, speech_idx[0] - 2)
    trail = min(n, speech_idx[-1] + 3)

    gap_markers = []
    out_chunks = []
    out_samples = 0
    fade = int(sr * 0.012)
    cur = lead
    i = lead

    def append_seg(s_idx, e_idx):
        nonlocal out_samples
        chunk = audio[s_idx * hop : e_idx * hop].copy()
        if len(chunk) == 0:
            return
        if out_chunks and len(chunk) > fade and len(out_chunks[-1]) > fade:
            w = np.linspace(0.0, 1.0, fade, dtype=np.float32)
            out_chunks[-1][-fade:] = out_chunks[-1][-fade:] * (1.0 - w) + chunk[:fade] * w
            out_chunks.append(chunk[fade:])
            out_samples += len(chunk) - fade
        else:
            out_chunks.append(chunk)
            out_samples += len(chunk)

    while i < trail:
        if silent[i]:
            gs = i
            while i < trail and silent[i]:
                i += 1
            ge = i
            gdur = (ge - gs) * 0.01
            if gdur >= min_gap:
                cap = sent_cap if gdur >= sent_thresh else clause_cap
                half = int(round((cap / 2.0) / 0.01))
                append_seg(cur, min(ge, gs + half))
                gap_markers.append((out_samples / sr, gdur))
                cur = max(gs + half, ge - half)
        else:
            i += 1
    append_seg(cur, trail)
    return (np.concatenate(out_chunks) if out_chunks else audio), gap_markers


def split_by_gaps(duration: float, gap_markers, weights):
    k = len(weights)
    if k <= 1:
        return [(0.0, duration)]
    total_w = sum(weights)
    cum = 0.0
    targets = []
    for w in weights[:-1]:
        cum += w
        targets.append(duration * (cum / total_w))

    chosen = []
    used = set()
    for t_est in targets:
        best, best_score = None, 1e9
        for idx, (gt, gdur) in enumerate(gap_markers):
            if idx in used:
                continue
            dist = abs(gt - t_est)
            if dist <= max(1.8, duration * 0.16):
                score = dist - min(gdur, 0.9) * 0.55
                if score < best_score:
                    best_score, best = score, idx
        if best is not None:
            used.add(best)
            chosen.append(gap_markers[best][0])
        else:
            chosen.append(t_est)

    chosen.sort()
    pts = [0.0] + chosen + [duration]
    bounds = []
    for a, b in zip(pts[:-1], pts[1:]):
        b = max(b, a + 0.15)
        bounds.append((a, min(b, duration)))
    bounds[-1] = (bounds[-1][0], duration)
    return bounds


def _lp(sig, cutoff):
    b, a = butter(2, min(0.95, cutoff / (SR / 2)), btype="low")
    return lfilter(b, a, sig).astype(np.float32)


def _hp(sig, cutoff):
    b, a = butter(2, max(0.002, cutoff / (SR / 2)), btype="high")
    return lfilter(b, a, sig).astype(np.float32)


def _bp(sig, lo, hi):
    b, a = butter(2, [max(0.002, lo / (SR / 2)), min(0.95, hi / (SR / 2))], btype="band")
    return lfilter(b, a, sig).astype(np.float32)


def synth_upbeat_bgm(total_sec: float, bpm: float = 114.0) -> np.ndarray:
    """Energetic 114 BPM Upbeat Tech / Nu-Disco groove (stereo 44.1kHz)."""
    n_samples = int(math.ceil(total_sec * SR))
    rng = np.random.default_rng(20261127)
    left = np.zeros(n_samples, dtype=np.float32)
    right = np.zeros(n_samples, dtype=np.float32)

    beat_sec = 60.0 / bpm
    step_sec = beat_sec / 4.0
    n_steps = int(math.ceil(total_sec / step_sec)) + 4

    tk = np.arange(int(0.22 * SR), dtype=np.float32) / SR
    kick = np.sin(2 * np.pi * np.cumsum(52.0 + 135.0 * np.exp(-tk * 38.0)) / SR) * np.exp(-tk * 14.5) * 0.85
    kick += np.sin(2 * np.pi * 1600 * tk) * np.exp(-tk * 140.0) * 0.22
    kick = np.tanh(kick * 1.3).astype(np.float32)

    tc = np.arange(int(0.16 * SR), dtype=np.float32) / SR
    clap = (_bp(rng.standard_normal(len(tc)).astype(np.float32), 950, 5200) * np.exp(-tc * 34.0) * 0.72
            + np.sin(2 * np.pi * 210 * tc) * np.exp(-tc * 36.0) * 0.35) * 0.72
    th = np.arange(int(0.045 * SR), dtype=np.float32) / SR
    chh = _hp(rng.standard_normal(len(th)).astype(np.float32), 6800) * np.exp(-th * 85.0) * 0.24
    toh = np.arange(int(0.14 * SR), dtype=np.float32) / SR
    ohh = _hp(rng.standard_normal(len(toh)).astype(np.float32), 6200) * np.exp(-toh * 22.0) * 0.20

    chords = [
        ([53, 56, 60, 63], 41),
        ([49, 53, 56, 60], 37),
        ([51, 56, 60, 63], 44),
        ([51, 55, 58, 61], 39),
    ]
    bass_pat = {0: (0, 2.5, 0.95), 3: (0, 1.5, 0.65), 6: (7, 2.0, 0.78), 8: (0, 2.0, 0.90),
                10: (10, 1.5, 0.72), 12: (12, 2.0, 0.82), 14: (7, 1.8, 0.75)}
    pluck_steps = {2: 0.75, 6: 0.65, 10: 0.80, 14: 0.65}

    def m2hz(m):
        return 440.0 * (2.0 ** ((m - 69) / 12.0))

    def add_m(s0, sig, pan=0.0):
        s1 = min(n_samples, s0 + len(sig))
        if s0 >= n_samples or s1 <= s0:
            return
        seg = sig[: s1 - s0]
        left[s0:s1] += seg * math.sqrt(0.5 * (1.0 - pan))
        right[s0:s1] += seg * math.sqrt(0.5 * (1.0 + pan))

    for step in range(n_steps):
        s0 = int(round(step * step_sec * SR))
        if s0 >= n_samples:
            break
        bar, in_bar = (step // 16) % 4, step % 16
        chord_notes, bass_root = chords[bar]

        if in_bar in (0, 4, 8, 12):
            add_m(s0, kick)
        if in_bar in (4, 12):
            add_m(s0, clap.astype(np.float32), 0.03)
        if in_bar in (2, 6, 10, 14):
            add_m(s0, ohh if in_bar == 14 else chh * 1.15, -0.18 if in_bar % 4 == 2 else 0.18)
        elif in_bar % 2 == 1:
            add_m(s0, chh * 0.65, 0.12)

        if in_bar in bass_pat:
            semi, dst, vel = bass_pat[in_bar]
            tb = np.arange(int(dst * step_sec * SR), dtype=np.float32) / SR
            hz = m2hz(bass_root + semi)
            raw_b = 0.55 * (2.0 * ((hz * tb) % 1.0) - 1.0) + 0.55 * np.sin(2 * np.pi * hz * tb)
            env_b = (1.0 - np.exp(-tb * 180.0)) * np.exp(-tb * 6.5)
            add_m(s0, _lp(raw_b * env_b, 480.0) * (0.48 * vel))

        if in_bar in pluck_steps:
            tp = np.arange(int(2.2 * step_sec * SR), dtype=np.float32) / SR
            cs = sum(np.sin(2 * np.pi * m2hz(m + 12) * tp) * 0.55 for m in chord_notes)
            env_p = (1.0 - np.exp(-tp * 220.0)) * np.exp(-tp * 10.5)
            add_m(s0, _lp(cs * env_p, 2400.0) * (0.14 * pluck_steps[in_bar]), -0.35 if in_bar in (2, 10) else 0.35)

    t_all = np.arange(n_samples, dtype=np.float32) / SR
    pump = 0.78 + 0.22 * np.clip(((t_all % beat_sec) / beat_sec) / 0.35, 0.0, 1.0)
    bgm = np.stack([left * pump, right * pump], axis=1)
    bgm = np.tanh((bgm / (np.max(np.abs(bgm)) + 1e-6)) * 1.15) * 0.85
    return bgm.astype(np.float32)


def make_sfx(kind: str) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "whoosh":
        t = np.arange(int(0.20 * SR), dtype=np.float32) / SR
        return (_bp(rng.standard_normal(len(t)).astype(np.float32), 450, 3400) * (np.sin(np.pi * t / 0.20) ** 1.4) * 0.38).astype(np.float32)
    if kind == "pop":
        t = np.arange(int(0.09 * SR), dtype=np.float32) / SR
        ph = 2 * np.pi * np.cumsum(420.0 + 780.0 * np.exp(-t * 48.0)) / SR
        return (np.sin(ph) * np.exp(-t * 36.0) * 0.42).astype(np.float32)
    if kind == "stamp":
        t = np.arange(int(0.18 * SR), dtype=np.float32) / SR
        ph = 2 * np.pi * np.cumsum(75.0 + 180.0 * np.exp(-t * 45.0)) / SR
        return (np.sin(ph) * np.exp(-t * 18.0) * 0.56
                + _bp(rng.standard_normal(len(t)).astype(np.float32), 1200, 4500) * np.exp(-t * 65.0) * 0.30).astype(np.float32)
    t = np.arange(int(0.045 * SR), dtype=np.float32) / SR
    return ((np.sin(2 * np.pi * 2400 * t) * 0.5 + np.sin(2 * np.pi * 4200 * t) * 0.3) * np.exp(-t * 110.0) * 0.34).astype(np.float32)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--beats-json", required=True, help="JSON list of {id, text, chunks?: [str], sfx?: str}")
    parser.add_argument("--out-dir", required=True, help="Directory for cached dry clips & timings.json")
    parser.add_argument("--out-wav", required=True, help="Final mastered stereo 44.1kHz WAV (-14 LUFS)")
    parser.add_argument("--dry-dir", default="", help="Optional existing dry audio dir to reuse without re-calling TTS")
    parser.add_argument("--provider", choices=["edge", "breeze"], default="edge")
    parser.add_argument("--voice", default="zh-CN-YunxiNeural", help="edge-tts voice or Breeze voice_id")
    parser.add_argument("--rate", default="+8%", help="edge-tts rate (ignored for Breeze 1.0x)")
    parser.add_argument("--breeze-instructions", default="用专业科技媒体主播的语气讲述，干脆利落、咬字清脆分明、节奏明快有精神，不拖泥带水、不软糯黏糊。")
    parser.add_argument("--bgm", choices=["upbeat", "none"], default="upbeat")
    parser.add_argument("--bpm", type=float, default=114.0)
    parser.add_argument("--tighten-pauses", action="store_true", default=True)
    parser.add_argument("--no-tighten-pauses", dest="tighten_pauses", action="store_false")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--gap", type=float, default=0.26, help="Transition gap between chapters/beats")
    args = parser.parse_args()

    beats = json.loads(Path(args.beats_json).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dry_dir = Path(args.dry_dir) if args.dry_dir else out_dir

    cur_t = 0.25
    voice_tracks = []
    beat_meta = []
    subs_out = []
    sfx_events = []
    engine_used = "cached-dry"

    for idx, item in enumerate(beats):
        bid = item["id"]
        text = item["text"]
        chunks = item.get("chunks") or [text]
        cached_wav = dry_dir / f"{bid}.wav"
        cached_mp3 = dry_dir / f"{bid}.mp3"
        gtts_fallback = False

        if cached_wav.exists():
            src_audio = str(cached_wav)
        elif cached_mp3.exists():
            src_audio = str(cached_mp3)
        else:
            out_mp3 = str(out_dir / f"{bid}.mp3")
            if args.provider == "breeze":
                _synth_breeze(text, out_mp3, args.voice, 1.0, 1.6, args.breeze_instructions)
                engine_used = "breeze-tts-2"
            else:
                try:
                    asyncio.run(_synth_edge(text, out_mp3, args.voice, args.rate))
                    engine_used = "edge-tts"
                except Exception as exc:
                    print(f"[warn] edge-tts failed ({exc}); falling back to natural-pitch gTTS (no robot formant shift)")
                    _synth_gtts(text, out_mp3)
                    engine_used = "gtts-natural"
                    gtts_fallback = True
            src_audio = out_mp3

        raw = decode_to_mono_f32(src_audio, SR, gtts_tempo=1.18 if gtts_fallback else 1.0)
        if args.tighten_pauses:
            tight, gaps = tighten_pauses(raw, SR)
        else:
            tight, gaps = raw, []

        rms = float(np.sqrt(np.mean(tight ** 2) + 1e-12))
        tight = np.clip(tight * (0.19 / max(rms, 1e-4)), -0.95, 0.95)
        dur = len(tight) / SR

        st = 0.0 if idx == 0 else cur_t
        v_st = cur_t
        v_end = v_st + dur
        end_t = v_end + (args.gap if idx < len(beats) - 1 else 1.2)

        voice_tracks.append((v_st, tight))
        c_bounds = split_by_gaps(dur, gaps, [len(c) for c in chunks])
        for c_text, (cb, ce) in zip(chunks, c_bounds):
            subs_out.append({
                "start": round(v_st + cb, 3),
                "end": round(v_st + ce, 3),
                "zh": c_text,
                "chapter": bid,
            })

        sfx_kind = item.get("sfx", "whoosh" if idx > 0 else "stamp")
        if sfx_kind:
            sfx_events.append((v_st, sfx_kind))

        beat_meta.append({
            "id": bid,
            "start": round(st, 3),
            "voiceStart": round(v_st, 3),
            "voiceEnd": round(v_end, 3),
            "end": round(end_t, 3),
            "duration": round(dur, 3),
        })
        cur_t = end_t

    total_sec = beat_meta[-1]["end"]
    total_frames = int(math.ceil(total_sec * args.fps))
    n_samples = int(math.ceil(total_sec * SR))

    voice = np.zeros(n_samples, dtype=np.float32)
    for st, seg in voice_tracks:
        i0 = int(round(st * SR))
        i1 = min(n_samples, i0 + len(seg))
        voice[i0:i1] += seg[: i1 - i0]

    mix_l = voice * 0.95
    mix_r = voice * 0.95

    if args.bgm == "upbeat":
        env = np.convolve(np.abs(voice), np.ones(int(SR * 0.12), dtype=np.float32) / int(SR * 0.12), mode="same")
        duck = 1.0 - 0.48 * np.clip(env / 0.045, 0.0, 1.0)
        bgm = synth_upbeat_bgm(total_sec, bpm=args.bpm)
        fo = min(int(1.2 * SR), n_samples)
        bgm[-fo:, 0] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
        bgm[-fo:, 1] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
        mix_l = mix_l + bgm[:, 0] * 0.34 * duck
        mix_r = mix_r + bgm[:, 1] * 0.34 * duck

    sfx_cache = {k: make_sfx(k) for k in ("whoosh", "pop", "tick", "stamp")}
    for t_ev, kind in sfx_events:
        sig = sfx_cache.get(kind, sfx_cache["pop"])
        i0 = int(round(t_ev * SR))
        i1 = min(n_samples, i0 + len(sig))
        if i0 < n_samples and i1 > i0:
            mix_l[i0:i1] += sig[: i1 - i0] * 0.65
            mix_r[i0:i1] += sig[: i1 - i0] * 0.65

    stereo = np.tanh(np.stack([mix_l, mix_r], axis=1) * 1.05) * 0.94
    Path(args.out_wav).parent.mkdir(parents=True, exist_ok=True)
    raw_wav = str(args.out_wav) + ".raw.wav"
    with wave.open(raw_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())

    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", raw_wav,
         "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=4.0", "-ar", str(SR), "-ac", "2", str(args.out_wav)],
        check=True,
    )
    os.remove(raw_wav)

    summary = {
        "engine": engine_used,
        "voice": args.voice,
        "bgm": args.bgm,
        "bpm": args.bpm,
        "fps": args.fps,
        "totalDuration": round(total_sec, 3),
        "totalFrames": total_frames,
        "chapters": beat_meta,
        "subs": subs_out,
    }
    (out_dir / "timings.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Mastered {args.out_wav}: {total_sec:.2f}s ({total_frames} frames), engine={engine_used}, {len(subs_out)} subs")


if __name__ == "__main__":
    main()
