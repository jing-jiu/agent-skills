#!/usr/bin/env python3
"""Procedural 48kHz stereo 3-act soundtrack synthesizer for visual-poetry shorts."""

import argparse
import os
import wave
import numpy as np


SR = 48000


def lowpass_1pole(sig: np.ndarray, cutoff_hz: float, sr: int = SR) -> np.ndarray:
    alpha = 1.0 - np.exp(-2.0 * np.pi * cutoff_hz / sr)
    out = np.empty_like(sig)
    y = 0.0
    for i in range(len(sig)):
        y += alpha * (sig[i] - y)
        out[i] = y
    return out


def felt_piano_note(freq: float, dur: float, amp: float = 0.22) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.014)) * np.exp(-t / (dur * 0.48))
    wave_sig = (
        1.00 * np.sin(2.0 * np.pi * freq * t)
        + 0.32 * np.sin(2.0 * np.pi * freq * 2.0 * t) * np.exp(-t / 0.45)
        + 0.10 * np.sin(2.0 * np.pi * freq * 3.0 * t) * np.exp(-t / 0.22)
    )
    return amp * env * wave_sig


def add_stereo(buf_l: np.ndarray, buf_r: np.ndarray, mono: np.ndarray, t0: float, pan: float = 0.0):
    i0 = int(t0 * SR)
    if i0 >= len(buf_l):
        return
    i1 = min(len(buf_l), i0 + len(mono))
    seg = mono[: i1 - i0]
    gl = np.sqrt(0.5 * (1.0 - pan))
    gr = np.sqrt(0.5 * (1.0 + pan))
    buf_l[i0:i1] += seg * gl
    buf_r[i0:i1] += seg * gr


def synth_paper_fold(rng: np.random.Generator, dur: float = 0.28) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    hp = noise - lowpass_1pole(noise, 1800.0)
    bp = lowpass_1pole(hp, 6500.0)
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.4 * np.exp(-t / 0.14)
    return 0.18 * bp * env


def synth_water_drop(freq_start: float = 720.0, dur: float = 0.22) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = freq_start * (1.0 + 1.8 * (t / dur))
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / 0.045)
    return 0.24 * np.sin(phase) * env


def synth_wind_bed(rng: np.random.Generator, duration: float, peak_t: float = 4.8) -> tuple[np.ndarray, np.ndarray]:
    n = int(duration * SR)
    t = np.arange(n) / SR
    raw_l = rng.standard_normal(n)
    raw_r = rng.standard_normal(n)
    bed_l = lowpass_1pole(raw_l, 420.0) - lowpass_1pole(raw_l, 95.0)
    bed_r = lowpass_1pole(raw_r, 460.0) - lowpass_1pole(raw_r, 105.0)
    swell = np.exp(-0.5 * ((t - peak_t) / 2.2) ** 2)
    base = 0.15 + 0.85 * swell
    fade_in = np.clip(t / 1.2, 0.0, 1.0)
    fade_out = np.clip((duration - t) / 1.6, 0.0, 1.0)
    env = 0.28 * base * fade_in * fade_out
    return bed_l * env, bed_r * env


def generate_soundtrack(mode: str, duration: float, out_path: str, seed: int = 42):
    rng = np.random.default_rng(seed)
    n = int(duration * SR)
    buf_l = np.zeros(n, dtype=np.float64)
    buf_r = np.zeros(n, dtype=np.float64)

    if mode == "paper":
        for t0, pan in [(0.18, -0.15), (0.62, 0.12), (1.08, -0.08)]:
            add_stereo(buf_l, buf_r, synth_paper_fold(rng), t0, pan)
    elif mode == "water":
        for t0, freq, pan in [(0.35, 680.0, -0.2), (1.15, 820.0, 0.18), (4.20, 740.0, 0.05)]:
            add_stereo(buf_l, buf_r, synth_water_drop(freq), t0, pan)
    else:
        for t0, pan in [(0.25, -0.1), (0.95, 0.15)]:
            add_stereo(buf_l, buf_r, synth_paper_fold(rng, 0.36) * 0.65, t0, pan)

    wl, wr = synth_wind_bed(rng, duration, peak_t=duration * 0.44)
    buf_l += wl
    buf_r += wr

    arp = [
        (1.55, 293.66, 2.8, 0.18, -0.25),
        (2.15, 369.99, 2.6, 0.17, -0.10),
        (2.75, 440.00, 2.8, 0.19, 0.08),
        (3.40, 554.37, 2.9, 0.18, 0.22),
        (4.10, 659.25, 3.2, 0.20, 0.30),
        (4.95, 880.00, 3.2, 0.15, -0.18),
        (5.85, 739.99, 3.1, 0.16, 0.12),
        (6.85, 659.25, 3.4, 0.15, -0.08),
        (8.10, 587.33, 2.8, 0.16, 0.00),
    ]
    for t0, freq, ndur, amp, pan in arp:
        if t0 < duration - 0.5:
            add_stereo(buf_l, buf_r, felt_piano_note(freq, min(ndur, duration - t0), amp), t0, pan)

    t = np.arange(n) / SR
    tail = np.clip((duration - t) / 0.85, 0.0, 1.0)
    buf_l = np.tanh(buf_l * tail * 1.15) * 0.88
    buf_r = np.tanh(buf_r * tail * 1.15) * 0.88

    interleaved = np.empty(n * 2, dtype=np.int16)
    interleaved[0::2] = np.clip(buf_l * 32767.0, -32767, 32767).astype(np.int16)
    interleaved[1::2] = np.clip(buf_r * 32767.0, -32767, 32767).astype(np.int16)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())
    print(f"Saved {mode} soundtrack ({duration:.2f}s, 48kHz stereo) -> {out_path}")


def main():
    p = argparse.ArgumentParser(description="Synthesize 3-act ambient soundtrack for visual-poetry shorts.")
    p.add_argument("--mode", choices=["paper", "wind", "water"], default="paper")
    p.add_argument("--duration", type=float, default=11.0)
    p.add_argument("--out", required=True)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    generate_soundtrack(args.mode, args.duration, args.out, args.seed)


if __name__ == "__main__":
    main()
