#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Region B: precise onset/offset detection on the summed 6-tone energy.

Instead of guessing grouping, detect the actual bursts by looking at the total
in-band energy over time at 1-sample resolution (smoothed), and report every
contiguous active run with its exact start, end, and which tones are on.
"""
import math, struct, wave
from pathlib import Path
import numpy as np

WAV = Path(r"D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav")
GRID = [1203.0, 1281.0, 1359.0, 1438.0, 1516.0, 1594.0]


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        nch, sw, sr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(nf)
    v = np.frombuffer(raw, dtype="<i2").astype(np.float64)
    if nch > 1:
        v = v.reshape(-1, nch)[:, 0]
    return v, sr


def main():
    x, sr = read_wav(WAV)
    x = x - x.mean()
    B0, B1 = 72063, 129562
    seg = x[B0:B1 + 1]
    n = len(seg)

    # band-pass by heterodyne: for each grid tone, mix down and low-pass
    t = np.arange(n)
    envelopes = []
    for f in GRID:
        mix = seg * np.exp(-2j * np.pi * f * t / sr)
        # moving average 8 ms
        w = 64
        ker = np.ones(w) / w
        env = np.abs(np.convolve(mix, ker, mode="same"))
        envelopes.append(env)
    E = np.array(envelopes)            # 6 x n
    tot = E.sum(axis=0)
    tot = tot / tot.max()

    # threshold on total energy
    thr = 0.12
    active = tot > thr
    print(f"[*] active fraction {active.mean():.3f}")

    runs = []
    i = 0
    while i < n:
        if active[i]:
            j = i
            while j < n and active[j]:
                j += 1
            runs.append((i, j))
            i = j
        else:
            i += 1
    print(f"[*] {len(runs)} contiguous active runs")

    for k, (a, b) in enumerate(runs):
        dur = (b - a) / sr * 1000
        prof = E[:, a:b].mean(axis=1)
        prof = prof / prof.max()
        bits = "".join("1" if v > 0.45 else "." for v in prof)
        print(f"  run {k:3d}: {a:6d}-{b:6d}  start={(a)/sr*1000:8.2f}ms dur={dur:6.2f}ms  {bits}  "
              + " ".join(f"{v:.2f}" for v in prof))
        if k > 60:
            print("  ...")
            break

    # gaps between runs
    print("\n[*] gaps (ms):")
    gaps = [(runs[i + 1][0] - runs[i][1]) / sr * 1000 for i in range(len(runs) - 1)]
    print("   " + " ".join(f"{g:.2f}" for g in gaps))
    print("\n[*] durations (ms):")
    durs = [(b - a) / sr * 1000 for a, b in runs]
    print("   " + " ".join(f"{d:.2f}" for d in durs))

    np.save(Path(__file__).parent / "env6.npy", E)
    print(f"\n[*] saved env6.npy {E.shape}")


if __name__ == "__main__":
    main()
