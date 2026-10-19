#!/usr/bin/env python3
"""Synthesise the strips' sound effects (no recordings, so nothing to license).

snore.wav: two slow snores, each a fluttering inhale (soft palate rattling at ~30 Hz)
and a breathy exhale with a light lip puff. Used for strip 12's "Izzzzzz".

usage: python3 make_sfx.py
"""
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter

SR = 24000
HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(12)


def band(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
    return lfilter(b, a, x)


def env(n, attack, release):
    t = np.linspace(0, 1, n)
    return np.minimum(1, t / attack) * np.minimum(1, (1 - t) / release) ** 1.5


def inhale(sec=1.3):
    n = int(sec * SR)
    t = np.arange(n) / SR
    rate = 28 + 6 * np.sin(np.pi * t / sec)  # the flutter speeds up then slows
    phase = 2 * np.pi * np.cumsum(rate) / SR
    flutter = (0.5 + 0.5 * np.cos(phase)) ** 6  # one burst per palate flap
    flutter *= 1 + 0.25 * rng.standard_normal(n).cumsum() / np.sqrt(np.arange(1, n + 1))
    noise = rng.standard_normal(n)
    rattle = band(noise, 90, 700) * flutter * 2.2 + band(noise, 400, 1600) * 0.25
    return rattle * env(n, 0.35, 0.25)


def exhale(sec=1.0):
    n = int(sec * SR)
    noise = rng.standard_normal(n)
    breath = band(noise, 250, 1800) * 0.35
    puff = np.zeros(n)
    k = int(0.18 * SR)
    puff[:k] = band(rng.standard_normal(k), 80, 400) * np.hanning(k) * 0.8  # soft "puh"
    return (breath + puff) * env(n, 0.15, 0.6)


def main():
    gap = np.zeros(int(0.25 * SR))
    pause = np.zeros(int(0.5 * SR))
    audio = np.concatenate([inhale(), gap, exhale(), pause, inhale(1.4), gap, exhale(1.1)])
    audio = audio / np.abs(audio).max() * 0.8
    out = HERE / "snore.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())
    print(f"wrote {out} ({len(audio) / SR:.1f} s)")


if __name__ == "__main__":
    main()
