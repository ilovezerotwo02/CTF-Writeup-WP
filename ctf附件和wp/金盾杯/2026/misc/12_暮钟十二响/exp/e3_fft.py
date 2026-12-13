#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Full FFT map of the whole wav: which frequencies are active where."""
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
    print(f"[*] {len(x)} samples @ {sr} Hz = {len(x)/sr:.3f} s")

    # spectrogram: 512-sample frames, hop 256
    N, H = 512, 256
    frames = (len(x) - N) // H + 1
    win = np.hanning(N)
    S = np.zeros((frames, N // 2 + 1))
    for i in range(frames):
        seg = x[i * H:i * H + N] * win
        S[i] = np.abs(np.fft.rfft(seg))
    freqs = np.fft.rfftfreq(N, 1 / sr)

    # report top spectral peaks per 0.5 s block
    print("\n[*] dominant peaks per 0.5 s block:")
    block = int(0.5 * sr / H)
    for b in range(0, frames, block):
        chunk = S[b:b + block].max(axis=0)
        idx = np.argsort(chunk)[::-1][:6]
        idx = sorted(int(i) for i in idx if freqs[i] > 20)
        t = b * H / sr
        peaks = ", ".join(f"{freqs[i]:.0f}Hz({chunk[i]/chunk.max():.2f})" for i in idx)
        print(f"  t={t:5.2f}s  {peaks}")

    # overall frequency histogram (summed energy)
    tot = S.sum(axis=0)
    order = np.argsort(tot)[::-1][:40]
    print("\n[*] top 40 frequencies overall:")
    for i in sorted(int(j) for j in order if freqs[j] > 20):
        print(f"    {freqs[i]:8.1f} Hz   energy={tot[i]:12.0f}   rel={tot[i]/tot.max():.4f}")


if __name__ == "__main__":
    main()
