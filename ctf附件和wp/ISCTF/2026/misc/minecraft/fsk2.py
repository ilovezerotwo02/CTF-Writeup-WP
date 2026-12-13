import sys, os, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

B = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets"

def load(p):
    w = wave.open(p, 'rb')
    sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    d = w.readframes(n)
    if sw == 2:
        a = np.frombuffer(d, dtype='<i2').astype(np.float32)
    elif sw == 4:
        a = np.frombuffer(d, dtype='<i4').astype(np.float32)
    else:
        a = np.frombuffer(d, dtype=np.uint8).astype(np.float32) - 128
    if ch > 1:
        a = a.reshape(-1, ch).mean(1)
    w.close()
    return a, sr

a, sr = load(os.path.join(B, "ham.wav"))
print("sr", sr, "len_s", round(len(a) / sr, 3), "n", len(a))

hop = 441            # 10 ms
nfft = 4096
win = np.hanning(nfft).astype(np.float32)
nf = 1 + (len(a) - nfft) // hop
freqs = np.fft.rfftfreq(nfft, 1.0 / sr)

def band_env(f0, f1):
    b0 = int(f0 / (sr / nfft)); b1 = int(f1 / (sr / nfft)) + 1
    out = np.empty(nf, dtype=np.float32)
    for i in range(nf):
        seg = a[i * hop: i * hop + nfft] * win
        S = np.abs(np.fft.rfft(seg))
        out[i] = np.sqrt((S[b0:b1] ** 2).mean())
    return out

eL = band_env(1480, 1640)
eH = band_env(1810, 1970)
print("eL mean %.1f max %.1f | eH mean %.1f max %.1f" % (eL.mean(), eL.max(), eH.mean(), eH.max()))

# 归一化后比较，避免两带整体增益差
rL = eL / (eL.mean() + 1e-9)
rH = eH / (eH.mean() + 1e-9)
tot = rL + rH + 1e-9
pL = rL / tot
bit = (pL < 0.5).astype(np.int8)     # 0 -> low tone dominant, 1 -> high
print("bit ones frac %.4f" % bit.mean())

# run 长度
def runs(b):
    out = []
    cur = b[0]; ln = 1
    for x in b[1:]:
        if x == cur:
            ln += 1
        else:
            out.append((int(cur), ln)); cur = x; ln = 1
    out.append((int(cur), ln))
    return out

R = runs(bit)
print("total runs", len(R))
from collections import Counter
c = Counter(l for _, l in R)
print("run-length histogram (hop=10ms):")
for l in sorted(c)[:25]:
    print("   len=%3d (%6.1f ms) : %5d" % (l, l * hop * 1000.0 / sr, c[l]))

# 切换点时间
sw = []
pos = 0
for s, l in R[:-1]:
    pos += l
    sw.append(pos * hop / sr)
print("\nfirst 40 switch times (s):")
print(["%.3f" % t for t in sw[:40]])
d = np.diff(np.array(sw))
print("\nswitch interval stats: min %.3f max %.3f mean %.3f median %.3f" % (d.min(), d.max(), d.mean(), np.median(d)))
h, edges = np.histogram(d, bins=40, range=(0, 0.6))
for i in range(40):
    if h[i]:
        print("   %.3f-%.3f s : %d" % (edges[i], edges[i + 1], h[i]))
