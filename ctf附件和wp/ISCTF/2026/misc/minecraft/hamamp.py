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
    return np.hypot(i, q)


a, sr = load(os.path.join(ROOT, "assets", "ham.wav"))
A1 = demod(a, sr, F1, 400.0)
A2 = demod(a, sr, F2, 400.0)
st = int(0.001 * sr)
a1, a2 = A1[::st], A2[::st]
r = a1 / (a1 + a2 + 1e-9)
bits = (r > 0.5).astype(np.int8)

# 段
segs = []
cur, c, start = bits[0], 1, 0
for i in range(1, len(bits)):
    if bits[i] == cur:
        c += 1
    else:
        segs.append((int(cur), start, c))
        cur, c, start = bits[i], i, 1
segs.append((int(cur), start, c))
print("segments:", len(segs))

# 每段峰值幅度：在段内取 A1+A2 的 90 分位
print("\n%-8s %-4s %-8s %-10s %-10s" % ("t(s)", "bit", "dur(ms)", "peak_tot", "peak_dom"))
rows = []
for v, s, l in segs:
    e = s + l
    tot = a1[s:e] + a2[s:e]
    if len(tot) == 0:
        continue
    pk = np.percentile(tot, 90)
    dom = np.percentile(a1[s:e] if v == 1 else a2[s:e], 90)
    rows.append((s / 1000.0, v, l, pk, dom))

for t, v, l, pk, dm in rows[:25]:
    print("%-8.3f %-4d %-8d %-10.0f %-10.0f" % (t, v, l, pk, dm))

# 长段（>100ms）的幅度分布 -> 看是否有台阶
longr = [x for x in rows if x[2] > 100]
print("\nlong segments:", len(longr))
ampe = np.array([x[3] for x in longr])
print("peak_tot: mean %.0f std %.0f min %.0f max %.0f" % (ampe.mean(), ampe.std(), ampe.min(), ampe.max()))
h, ed = np.histogram(ampe, bins=20)
for hh, e0, e1 in zip(h, ed[:-1], ed[1:]):
    print("  %8.0f-%8.0f : %d" % (e0, e1, hh))

# 短段（<=100ms）位置分布
short = [x for x in rows if x[2] <= 100]
print("\nshort segments:", len(short))
if short:
    ts = np.array([x[0] for x in short])
    print("time range %.2f .. %.2f s" % (ts.min(), ts.max()))
    h2, ed2 = np.histogram(ts, bins=25, range=(0, 249))
    for hh, e0, e1 in zip(h2, ed2[:-1], ed2[1:]):
        print("  %6.1f-%6.1f s : %d" % (e0, e1, hh))
