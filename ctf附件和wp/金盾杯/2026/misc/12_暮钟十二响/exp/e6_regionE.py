#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Region E (248000-278736): full characterisation. Unknown so far."""
import math, struct, wave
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
    print(f"[*] total {len(x)} samples = {len(x)/sr:.3f}s")

    E0, E1 = 248000, 278736
    seg = x[E0:E1 + 1].copy()
    print(f"[*] region E {len(seg)} samples = {len(seg)/sr*1000:.2f} ms, "
          f"peak={np.abs(seg).max():.1f}, rms={np.sqrt((seg**2).mean()):.1f}")

    # ---- spectrum overview
    N = 2048
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N))
    fr = np.fft.rfftfreq(N, 1 / sr)
    top = np.argsort(sp)[::-1][:25]
    print("\n[*] top spectral peaks:")
    for i in sorted(int(j) for j in top):
        if fr[i] > 30:
            print(f"    {fr[i]:8.1f} Hz  mag={sp[i]:10.1f} rel={sp[i]/sp.max():.3f}")

    # ---- spectrogram: is it time-varying?
    print("\n[*] spectrogram (256 frame, hop 64): peaks per frame")
    NF, H = 256, 64
    for i in range(0, (len(seg) - NF) // H + 1, 8):
        buf = seg[i * H:i * H + NF] * np.hanning(NF)
        s = np.abs(np.fft.rfft(buf, 2048))
        f2 = np.fft.rfftfreq(2048, 1 / sr)
        idx = np.argsort(s)[::-1][:4]
        idx = sorted(int(k) for k in idx if f2[k] > 30)
        t = (E0 + i * H) / sr * 1000
        print(f"  t={t:8.1f}ms  " + ", ".join(f"{f2[k]:.0f}Hz({s[k]/s.max():.2f})" for k in idx))

    # ---- envelope: bursts?
    env = np.abs(seg)
    w = 32
    env = np.convolve(env, np.ones(w) / w, mode="same")
    env /= env.max()
    thr = 0.15
    on = env > thr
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
    print(f"\n[*] {len(runs)} bursts (thr={thr})")
    for k, (a, b) in enumerate(runs[:40]):
        print(f"    burst {k:3d}: {a:6d}-{b:6d}  start={(E0+a)/sr*1000:9.2f}ms  dur={(b-a)/sr*1000:7.2f}ms")
    if len(runs) > 1:
        gaps = [(runs[i + 1][0] - runs[i][1]) / sr * 1000 for i in range(len(runs) - 1)]
        print("    gaps(ms): " + " ".join(f"{g:.2f}" for g in gaps[:40]))


if __name__ == "__main__":
    main()
