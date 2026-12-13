#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Region B is a grid of equally spaced tones. Map the 5 ms slot grid properly.

Grid: 1203, 1281, 1359, 1438, 1516, 1594 Hz  (step 78.1 Hz)  -> 6 tones
plus outer 1188/1672/1688 as window leakage of edge tones.
So: 6 possible symbols per slot = base-6 digit, or 2^? via on/off.

Determine per slot which of the 6 tones is present (max), and whether anything
is present at all.
"""
import json, math, struct, wave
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
    x /= np.abs(x).max()

    B0, B1 = 72063, 129562
    seg = x[B0:B1 + 1]
    print(f"[*] region B {len(seg)} samples = {len(seg)/sr*1000:.1f} ms")

    # try several slot sizes and offsets; score = how "quantised" the result is
    for slot_ms in (5, 2.5, 10, 1.25):
        for off in (0,):
            slot = int(round(slot_ms * sr / 1000))
            n = len(seg) // slot
            if n < 10:
                continue
            # FFT per slot (zero-pad to 512 for resolution at 15.6 Hz)
            N = 512
            win = np.hanning(slot)
            mags = np.zeros((n, len(GRID)))
            for i in range(n):
                buf = seg[i * slot:(i + 1) * slot] * win
                sp = np.abs(np.fft.rfft(buf, N))
                fr = np.fft.rfftfreq(N, 1 / sr)
                for j, f in enumerate(GRID):
                    k = int(round(f / (sr / N)))
                    mags[i, j] = sp[max(0, k - 1):k + 2].max()
            g = mags.max()
            if g == 0:
                continue
            mags /= g
            med = np.median(mags.max(axis=1))
            print(f"\n[*] slot={slot_ms} ms -> {n} slots, median peak {med:.3f}")
            # count distinct patterns
            pats = {}
            for i in range(n):
                r = mags[i]
                on = tuple(int(v > 0.35) for v in r)
                pats[on] = pats.get(on, 0) + 1
            top = sorted(pats.items(), key=lambda kv: -kv[1])[:12]
            for p, c in top:
                print(f"    {''.join(map(str,p))} x{c}")

    # save a detailed dump at 5 ms
    slot = int(round(5 * sr / 1000))
    n = len(seg) // slot
    N = 512
    win = np.hanning(slot)
    out = []
    for i in range(n):
        buf = seg[i * slot:(i + 1) * slot] * win
        sp = np.abs(np.fft.rfft(buf, N))
        vals = []
        for f in GRID:
            k = int(round(f / (sr / N)))
            vals.append(float(sp[max(0, k - 1):k + 2].max()))
        out.append(vals)
    arr = np.array(out)
    arr = arr / arr.max()
    np.save(Path(__file__).parent / "grid6.npy", arr)
    print(f"\n[*] saved grid6.npy {arr.shape}")


if __name__ == "__main__":
    main()
