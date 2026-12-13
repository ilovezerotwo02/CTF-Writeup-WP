import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import wave

ROOT = os.path.dirname(os.path.abspath(__file__))
F1 = 1549.9102
F2 = 1901.5415

w = wave.open(os.path.join(ROOT, "assets", "ham.wav"), "rb")
n = w.getnframes()
ch = w.getnchannels()
sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
if ch > 1:
    a = a[:len(a) // ch * ch].reshape(-1, ch).mean(axis=1)
w.close()
print("samples", len(a), "sr", sr, "dur %.3f" % (len(a) / sr))

HOP = 44          # 1 ms
WIN = 882         # 20 ms
t = np.arange(WIN) / sr
C1 = np.column_stack([np.sin(2 * np.pi * F1 * t), np.cos(2 * np.pi * F1 * t)])
C2 = np.column_stack([np.sin(2 * np.pi * F2 * t), np.cos(2 * np.pi * F2 * t)])

frames = (len(a) - WIN) // HOP
ratio = np.zeros(frames)
amp1 = np.zeros(frames)
amp2 = np.zeros(frames)
for i in range(frames):
    seg = a[i * HOP: i * HOP + WIN]
    s1, _, _, _ = np.linalg.lstsq(C1, seg, rcond=None)
    s2, _, _, _ = np.linalg.lstsq(C2, seg, rcond=None)
    a1 = np.hypot(s1[0], s1[1])
    a2 = np.hypot(s2[0], s2[1])
    amp1[i] = a1
    amp2[i] = a2
    ratio[i] = a1 / (a1 + a2 + 1e-9)

print("ratio mean %.4f min %.4f max %.4f" % (ratio.mean(), ratio.min(), ratio.max()))

# 只用两音都在响（总能量大）的帧判定，避免静音/淡入淡出误判
tot = amp1 + amp2
thr_tot = np.percentile(tot, 60)
valid = tot > thr_tot

lab = np.zeros(frames, dtype=np.int8)
lab[valid & (ratio > 0.5)] = 1
lab[valid & (ratio <= 0.5)] = 2
lab[~valid] = 0
print("valid frames", valid.sum(), "of", frames)

# 找切换点：连续同标签的段
runs = []
prev = None
start = 0
for i in range(frames):
    v = lab[i]
    if v == 0:
        continue
    if prev is None:
        prev = v
        start = i
        continue
    if v != prev:
        runs.append((prev, (i - start) * HOP / sr, start * HOP / sr))
        prev = v
        start = i
if prev is not None:
    runs.append((prev, (frames - start) * HOP / sr, start * HOP / sr))

print("runs", len(runs))
durs = np.array([r[1] for r in runs])
long_ = durs[durs > 0.30]
print("long runs (>0.30s):", len(long_), "min %.4f max %.4f" % (long_.min(), long_.max()))
hist, edges = np.histogram(long_, bins=40)
for h, e0, e1 in zip(hist, edges[:-1], edges[1:]):
    if h:
        print("  %.4f-%.4f : %d" % (e0, e1, h))

# 精确打印每个长段的时长（取整到 ms）
print("\nfirst 80 long run durations (ms):")
print([round(x * 1000, 1) for x in long_[:80]])
print("\nunique rounded to 5ms:")
u, c = np.unique(np.round(long_ * 200) / 200, return_counts=True)
for uu, cc in zip(u, c):
    print("  %.3f : %d" % (uu, cc))
