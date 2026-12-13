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

# 1 ms 抽点
st = int(0.001 * sr)
a1 = A1[::st]
a2 = A2[::st]
tot = a1 + a2
r = a1 / (tot + 1e-9)

# 用双峰中点做判决
lo = np.percentile(r, 10)
hi = np.percentile(r, 90)
mid = (lo + hi) / 2
print("lo %.4f hi %.4f mid %.4f" % (lo, hi, mid))
bits = (r > mid).astype(np.int8)
print("total 1ms samples:", len(bits), "ones frac %.4f" % bits.mean())

# run 长度直方图
runs = []
cur = bits[0]
c = 1
for b in bits[1:]:
    if b == cur:
        c += 1
    else:
        runs.append((int(cur), c))
        cur = b
        c = 1
runs.append((int(cur), c))
print("runs:", len(runs))
cnt = Counter(l for v, l in runs)
print("run length histogram (top 20 by length):")
for l in sorted(cnt)[:40]:
    print("   len=%3d : %d" % (l, cnt[l]))
print("max run:", max(len(set()) or [0]) if False else max(l for v, l in runs))

print("\nfirst 120 runs (val,len):")
print([(v, l) for v, l in runs[:120]])
