#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test: are the A-region tones exactly the standard CTCSS (PL) tone table?

CTCSS standard tones (Hz):
67.0 71.9 74.4 77.0 79.7 82.5 85.4 88.5 91.5 94.8 97.4 100.0 103.5 107.2
110.9 114.8 118.8 123.0 127.3 131.8 136.5 141.3 146.2 151.4 156.7 162.2
167.9 173.8 179.9 186.2 192.8 203.5 210.7 218.1 225.7 233.6 241.8 250.3
"""
from pathlib import Path
import numpy as np
import struct, wave

WAV = Path(r"D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav")

CTCSS = [67.0, 71.9, 74.4, 77.0, 79.7, 82.5, 85.4, 88.5, 91.5, 94.8, 97.4,
         100.0, 103.5, 107.2, 110.9, 114.8, 118.8, 123.0, 127.3, 131.8,
         136.5, 141.3, 146.2, 151.4, 156.7, 162.2, 167.9, 173.8, 179.9,
         186.2, 192.8, 203.5, 210.7, 218.1, 225.7, 233.6, 241.8, 250.3]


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

    # ---- Region A: 12 bells, 4000-61371
    A0, A1 = 4000, 61371
    seg = x[A0:A1 + 1]
    print(f"[*] region A {len(seg)} samples = {len(seg)/sr*1000:.1f} ms")

    # find onsets: envelope over the low band
    env = np.abs(seg)
    env = np.convolve(env, np.ones(80) / 80, mode="same")
    env /= env.max()
    on = env > 0.08
    runs = []
    i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]:
                j += 1
            runs.append((i, j))
            i = j
        else:
            i += 1
    runs = [r for r in runs if r[1] - r[0] > 200]
    print(f"[*] {len(runs)} bell strikes in region A")

    # For each strike, measure the dominant frequency precisely
    print("\n[*] per-strike dominant frequency (200 ms window from onset):")
    found = []
    for k, (a, b) in enumerate(runs):
        w0 = a
        w1 = min(len(seg), a + int(0.20 * sr))
        buf = seg[w0:w1]
        m = len(buf)
        S = np.abs(np.fft.rfft(buf * np.hanning(m), 1 << 16))
        f = np.fft.rfftfreq(1 << 16, 1 / sr)
        lo = np.searchsorted(f, 50)
        hi = np.searchsorted(f, 400)
        idx = lo + int(np.argmax(S[lo:hi]))
        # parabolic
        if 0 < idx < len(S) - 1:
            a1, b1, c1 = S[idx - 1], S[idx], S[idx + 1]
            den = a1 - 2 * b1 + c1
            d = 0.5 * (a1 - c1) / den if den else 0
            fr = f[idx] + d * (f[1] - f[0])
        else:
            fr = f[idx]
        found.append(fr)
        # nearest CTCSS
        near = min(CTCSS, key=lambda t: abs(t - fr))
        print(f"  strike {k:2d}: t={(A0+a)/sr*1000:8.1f}ms  f={fr:8.3f} Hz   "
              f"nearest CTCSS {near:6.1f} (diff {fr-near:+.3f})  idx={CTCSS.index(near)}")

    print("\n[*] sorted frequencies:", " ".join(f"{f:.1f}" for f in sorted(found)))
    diffs = [b - a for a, b in zip(sorted(found), sorted(found)[1:])]
    print("[*] successive diffs:", " ".join(f"{d:.2f}" for d in diffs))

    # Are they exactly CTCSS?
    errs = []
    for fr in found:
        near = min(CTCSS, key=lambda t: abs(t - fr))
        errs.append(abs(fr - near))
    print(f"[*] mean |f - nearest CTCSS| = {np.mean(errs):.3f} Hz")

    # Alternatively: equal temperament semitones from some base
    print("\n[*] check equal-temperament hypothesis (12 semitones):")
    if len(found) >= 2:
        ratios = [found[i + 1] / found[i] for i in range(len(found) - 1)]
        print("    ratios:", " ".join(f"{r:.5f}" for r in ratios))
        print(f"    2^(1/12) = {2**(1/12):.5f}")


if __name__ == "__main__":
    main()
