#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Find ALL distinct frequencies in region B precisely (no assumed grid)."""
import struct, wave
from pathlib import Path
import numpy as np

WAV = Path(r"D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav")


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
    print(f"[*] region B {n} samples = {n/sr*1000:.2f} ms")

    # Long FFT of the whole region with high zero-padding to find exact tones
    NFFT = 1 << 18
    S = np.abs(np.fft.rfft(seg * np.hanning(n), NFFT))
    f = np.fft.rfftfreq(NFFT, 1 / sr)
    # local maxima above a threshold
    thr = S.max() * 0.02
    peaks = []
    for i in range(2, len(S) - 2):
        if S[i] > thr and S[i] >= S[i - 1] and S[i] >= S[i + 1]:
            a, b, c = S[i - 1], S[i], S[i + 1]
            den = a - 2 * b + c
            d = 0.5 * (a - c) / den if den else 0
            peaks.append((f[i] + d * (f[1] - f[0]), S[i]))
    peaks.sort(key=lambda t: -t[1])
    print(f"[*] {len(peaks)} peaks above {thr:.0f}")
    print("[*] top 30 peaks (freq Hz, magnitude):")
    for fr, mg in peaks[:30]:
        print(f"    {fr:9.3f} Hz  {mg:10.1f}  rel={mg/S.max():.4f}")

    # cluster peaks into tone families
    print("\n[*] distinct tone families (cluster within 15 Hz):")
    fams = []
    for fr, mg in peaks:
        for fam in fams:
            if abs(fam[0] - fr) < 15:
                fam[1].append((fr, mg))
                break
        else:
            fams.append([fr, [(fr, mg)]])
    fams.sort(key=lambda t: -max(m for _, m in t[1]))
    for center, members in fams[:20]:
        best = max(members, key=lambda t: t[1])
        tot = len(members)
        print(f"    ~{center:8.2f} Hz  top={best[0]:8.2f} Hz mag={best[1]:9.1f}  ({tot} peaks)")

    # ratios vs lowest
    if fams:
        lo = min(f[0] for f in fams[:12])
        print(f"\n[*] ratios vs {lo:.2f} Hz:")
        for center, members in sorted(fams[:12], key=lambda t: t[0]):
            best = max(members, key=lambda t: t[1])
            print(f"    {best[0]:8.2f} Hz  ratio={best[0]/lo:6.3f}  "
                  f"semitones={12*np.log2(best[0]/lo):+7.2f}")


if __name__ == "__main__":
    main()
