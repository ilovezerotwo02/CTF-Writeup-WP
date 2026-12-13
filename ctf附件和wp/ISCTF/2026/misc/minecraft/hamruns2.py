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
    return i, q


a, sr = load(os.path.join(ROOT, "assets", "ham.wav"))
i1, q1 = demod(a, sr, F1, 400.0)
i2, q2 = demod(a, sr, F2, 400.0)
A1 = np.hypot(i1, q1)
A2 = np.hypot(i2, q2)

st = int(0.001 * sr)
a1, a2 = A1[::st], A2[::st]
r = a1 / (a1 + a2 + 1e-9)
bits = (r > 0.5).astype(np.int8)

segs = []
cur, c, start = int(bits[0]), 1, 0
for k in range(1, len(bits)):
    if bits[k] == cur:
        c += 1
    else:
        segs.append((cur, start, c))
        cur, c, start = int(bits[k]), 1, k
segs.append((cur, start, c))
print("segments", len(segs))

with open(os.path.join(ROOT, "ham_runs.txt"), "w", encoding="utf-8") as f:
    for v, s, l in segs:
        f.write("%d\t%.4f\t%d\n" % (v, s / 1000.0, l))

durs = np.array([l for v, s, l in segs], dtype=np.float64)
times = np.array([s / 1000.0 for v, s, l in segs])

# 只看主体（跳过前 3 秒）
m = times > 3.0
d = durs[m]
t = times[m]
print("body segments", len(d), "min %.0f max %.0f median %.0f" % (d.min(), d.max(), np.median(d)))

# 主体里时长分布的众数（取 4 位）
u, c2 = np.unique(np.round(d / 2) * 2, return_counts=True)
top = sorted(zip(c2, u), reverse=True)[:12]
print("top durations (ms):", [(int(uu), int(cc)) for cc, uu in top])

# 找偏离 (490,512) 的段
dev = []
for k in range(len(segs)):
    v, s, l = segs[k]
    if s / 1000.0 < 3.0:
        continue
    if not (470 <= l <= 530):
        dev.append((s / 1000.0, v, l))
print("\ndeviating segments (not 470-530ms):", len(dev))
for x in dev[:80]:
    print("   t=%8.3f bit=%d dur=%4d ms" % x)

# 前后相邻段的值，看是否出现同值相邻（应为0）
same = 0
for k in range(1, len(segs)):
    if segs[k][0] == segs[k - 1][0] and segs[k][2] > 20 and segs[k - 1][2] > 20:
        same += 1
print("\nadjacent same-value long pairs:", same)
