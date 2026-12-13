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

# 每 1 秒的切换次数
sec = len(bits) // 1000
sw = np.zeros(sec, dtype=int)
for s in range(sec):
    seg = bits[s * 1000:(s + 1) * 1000]
    sw[s] = int((np.diff(seg) != 0).sum())

print("per-second switch counts (1st 60 s):")
for s in range(0, 60):
    bar = "#" * min(sw[s], 60)
    print("  %3ds %3d %s" % (s, sw[s], bar))

print("\nper-second switch counts (60-130 s):")
for s in range(60, 130):
    bar = "#" * min(sw[s], 60)
    print("  %3ds %3d %s" % (s, sw[s], bar))

print("\nper-second switch counts (130-249 s):")
for s in range(130, sec):
    bar = "#" * min(sw[s], 60)
    print("  %3ds %3d %s" % (s, sw[s], bar))

fast = np.where(sw > 6)[0]
print("\nseconds with >6 switches:", len(fast))
if len(fast):
    # 连续区间
    grp = []
    s0 = fast[0]
    p = fast[0]
    for x in fast[1:]:
        if x == p + 1:
            p = x
        else:
            grp.append((s0, p))
            s0 = p = x
    grp.append((s0, p))
    print("contiguous fast regions:", grp)
