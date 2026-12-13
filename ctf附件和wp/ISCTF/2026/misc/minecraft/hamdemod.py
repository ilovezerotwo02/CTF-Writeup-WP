import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np, wave

ROOT = os.path.dirname(os.path.abspath(__file__))
F1, F2 = 1549.9102, 1901.5415


def load(p):
    w = wave.open(p, "rb")
    n, ch, sr = w.getnframes(), w.getnchannels(), w.getframerate()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1:
        a = a[:len(a) // ch * ch].reshape(-1, ch)
    w.close()
    return a, sr


def lp(x, sr, fc, taps=257):
    n = np.arange(taps) - (taps - 1) / 2
    h = np.sinc(2 * fc / sr * n) * np.hamming(taps)
    h /= h.sum()
    return np.convolve(x, h, mode="same")


def demod(x, sr, f0, fc=200.0):
    n = np.arange(len(x))
    c = np.cos(2 * np.pi * f0 * n / sr)
    s = np.sin(2 * np.pi * f0 * n / sr)
    i = lp(x * c, sr, fc)
    q = lp(x * s, sr, fc)
    return np.hypot(i, q)


a, sr = load(os.path.join(ROOT, "assets", "ham.wav"))
if a.ndim > 1:
    a = a.mean(axis=1)
print("ham samples", len(a), "sr", sr, "dur %.4f" % (len(a) / sr))

A1 = demod(a, sr, F1, 200.0)
A2 = demod(a, sr, F2, 200.0)
print("A1 mean %.1f max %.1f" % (A1.mean(), A1.max()))
print("A2 mean %.1f max %.1f" % (A2.mean(), A2.max()))

# 10 ms 抽一格，看包络的最细变化
step = int(0.001 * sr)
r = A1[::step] / (A1[::step] + A2[::step] + 1e-9)
print("\n1ms-resolution ratio, first 60 * 100 = 6 s:")
print(np.round(r[:6000:100], 3))

# 统计 ratio 分布：如果只有 0 和 1，就是干净的 keying；如果有中间值，就是 crossfade
hist, edges = np.histogram(r, bins=20, range=(0, 1))
for h, e0, e1 in zip(hist, edges[:-1], edges[1:]):
    print("  %.2f-%.2f : %d (%.2f%%)" % (e0, e1, h, 100.0 * h / len(r)))

mid = ((r > 0.2) & (r < 0.8)).sum()
print("\nframes with 0.2<r<0.8 (transition):", mid, "of", len(r))
