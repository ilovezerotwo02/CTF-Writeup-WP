import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np, wave
from collections import Counter

ROOT = os.path.dirname(os.path.abspath(__file__))
F1, F2 = 1549.9102, 1901.5415


def load(p):
    w = wave.open(p, "rb")
    n, ch, sr = w.getnframes(), w.getnchannels(), w.getframerate()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1:
        a = a[:len(a) // ch * ch].reshape(-1, ch).mean(axis=1)
    w.close()
    return a, sr


def lp(x, sr, fc, taps=129):
    n = np.arange(taps) - (taps - 1) / 2
    h = np.sinc(2 * fc / sr * n) * np.hamming(taps)
    h /= h.sum()
    return np.convolve(x, h, mode="same")


def demod(x, sr, f0, fc):
    n = np.arange(len(x))
    i = lp(x * np.cos(2 * np.pi * f0 * n / sr), sr, fc)
    q = lp(x * np.sin(2 * np.pi * f0 * n / sr), sr, fc)
    return np.hypot(i, q)


a, sr = load(os.path.join(ROOT, "assets", "ham.wav"))
A1 = demod(a, sr, F1, 400.0)
A2 = demod(a, sr, F2, 400.0)
st = int(0.001 * sr)
a1, a2 = A1[::st], A2[::st]
r = a1 / (a1 + a2 + 1e-9)
bits = (r > 0.5).astype(np.int8)

regions = [(60, 92), (102, 138), (148, 180)]
for (t0, t1) in regions:
    s0, s1 = int(t0 * 1000), int(t1 * 1000)
    seg = bits[s0:s1]
    segs = []
    cur, c = int(seg[0]), 1
    for k in range(1, len(seg)):
        if seg[k] == cur:
            c += 1
        else:
            segs.append((cur, c))
            cur, c = int(seg[k]), 1
    segs.append((cur, c))
    d = np.array([l for v, l in segs])
    print("\n=== region %d-%d s : %d segments ===" % (t0, t1, len(segs)))
    cnt = Counter(d)
    print("dur histogram (ms):", sorted(cnt.items())[:40])
    print("first 60 segs:", [(v, l) for v, l in segs[:60]])
