#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Region E: per-8ms constant tones on a ~39 Hz grid.

Each 64-sample hop has a single dominant tone. Recover the exact frequency of
every slot with high resolution (zero-padded FFT + parabolic interpolation),
then express it as a grid index k where f = k * f0.
"""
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


def refine(freqs, mags, k):
    """Parabolic interpolation around bin k."""
    if k <= 0 or k >= len(mags) - 1:
        return freqs[k]
    a, b, c = mags[k - 1], mags[k], mags[k + 1]
    denom = (a - 2 * b + c)
    if denom == 0:
        return freqs[k]
    d = 0.5 * (a - c) / denom
    return freqs[k] + d * (freqs[1] - freqs[0])


def main():
    x, sr = read_wav(WAV)
    x = x - x.mean()
    E0, E1 = 248000, 278736
    seg = x[E0:E1 + 1]
    n = len(seg)
    print(f"[*] region E {n} samples = {n/sr*1000:.2f} ms")

    for H in (64,):
        nslots = n // H
        NFFT = 16384
        res = []
        for i in range(nslots):
            buf = seg[i * H:(i + 1) * H]
            if np.abs(buf).max() < 1e-9:
                res.append(None)
                continue
            s = np.abs(np.fft.rfft(buf * np.hanning(H), NFFT))
            f = np.fft.rfftfreq(NFFT, 1 / sr)
            k = int(np.argmax(s))
            # ignore DC region
            lo = int(60 / (sr / NFFT))
            k = int(np.argmax(s[lo:]) + lo)
            res.append(refine(f, s, k))

        vals = [v for v in res if v is not None]
        print(f"[*] hop={H} ({H/sr*1000:.1f} ms) -> {nslots} slots, {len(vals)} with tone")
        print(f"[*] freq range {min(vals):.2f} .. {max(vals):.2f} Hz")

        # find the grid step
        srt = sorted(vals)
        diffs = [b - a for a, b in zip(srt, srt[1:]) if b - a > 1.0]
        if diffs:
            print(f"[*] smallest gaps: {[round(d,2) for d in sorted(diffs)[:15]]}")
        # candidate f0: fit k = round(f/f0) minimising residual
        best = None
        for f0 in np.arange(30.0, 60.0, 0.005):
            ks = np.round(np.array(vals) / f0)
            resid = np.abs(np.array(vals) - ks * f0)
            score = resid.mean()
            if best is None or score < best[0]:
                best = (score, f0)
        print(f"[*] best grid f0 = {best[1]:.4f} Hz, mean residual {best[0]:.4f} Hz")

        f0 = best[1]
        ks = [int(round(v / f0)) if v is not None else None for v in res]
        print(f"[*] grid indices: min={min(k for k in ks if k is not None)} "
              f"max={max(k for k in ks if k is not None)}")
        print("\n[*] slot table:")
        for i, (v, k) in enumerate(zip(res, ks)):
            if v is None:
                print(f"  {i:4d} t={(E0+i*H)/sr*1000:9.2f}ms  (silent)")
            else:
                print(f"  {i:4d} t={(E0+i*H)/sr*1000:9.2f}ms  f={v:8.2f}  k={k:4d}"
                      f"  resid={v-k*f0:+.2f}")

        np.save(Path(__file__).parent / "regE_freqs.npy", np.array([v if v else np.nan for v in res]))
        np.save(Path(__file__).parent / "regE_ks.npy", np.array([k if k is not None else -1 for k in ks]))


if __name__ == "__main__":
    main()
