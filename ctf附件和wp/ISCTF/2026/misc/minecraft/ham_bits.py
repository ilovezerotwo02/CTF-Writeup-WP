import sys, os, math
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np, wave

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\ham_bits.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

A = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav"
w = wave.open(A, "rb")
n = w.getnframes(); sr = w.getframerate()
sig = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64)
P(f"n={n} sr={sr} dur={n/sr:.3f}s")

F1, F2 = 1549.9102, 1901.5415

def goertzel(x, f, sr):
    """complex amplitude at freq f"""
    N = len(x)
    k = f * N / sr
    wv = 2 * math.pi * k / N
    c = math.cos(wv); s = math.sin(wv)
    coeff = 2 * c
    q1 = q2 = 0.0
    # vectorized goertzel
    idx = np.arange(N)
    phasor = np.exp(-1j * 2 * math.pi * f * idx / sr)
    return float(np.abs(np.dot(x, phasor))), float(np.angle(np.dot(x, phasor)))

# ---- 1) 细粒度分段：hop 5 ms，窗 40 ms，比较两带能量（用 Goertzel 峰值） ----
hop = int(0.005 * sr); win = int(0.040 * sr)
frames = (len(sig) - win) // hop
P(f"frames={frames} hop={hop} win={win}")
idx = np.arange(win)
ph1 = np.exp(-1j * 2 * math.pi * F1 * idx / sr)
ph2 = np.exp(-1j * 2 * math.pi * F2 * idx / sr)
e1 = np.zeros(frames); e2 = np.zeros(frames)
for i in range(frames):
    seg = sig[i*hop:i*hop+win]
    e1[i] = abs(np.dot(seg, ph1))
    e2[i] = abs(np.dot(seg, ph2))
tot = e1 + e2 + 1e-9
which = (e2 > e1).astype(np.int8)   # 1 = F2(1901), 0 = F1(1550)
conf = np.abs(e2 - e1) / tot
P(f"conf mean={conf.mean():.3f} min={conf.min():.3f}  frac(conf>0.5)={np.mean(conf>0.5):.3f}")

# 分段
bounds = [0]
for i in range(1, frames):
    if which[i] != which[i-1]:
        bounds.append(i)
bounds.append(frames)
segs = []
for a, b in zip(bounds[:-1], bounds[1:]):
    segs.append((a, b, int(which[a])))
P(f"segments={len(segs)}")

# 段长直方图（秒）
lens = np.array([(b-a)*hop/sr for a, b, _ in segs])
P("seg len: min=%.4f max=%.4f median=%.4f mean=%.4f" % (lens.min(), lens.max(), np.median(lens), lens.mean()))
h, ed = np.histogram(lens, bins=20)
for c, e in zip(h, ed[:-1]):
    if c: P(f"   {e:.3f}-{e+ (ed[1]-ed[0]):.3f}s : {c}")

# 打印前 80 段
P("\nfirst 80 segments (idx, start_s, dur_s, tone):")
for i, (a, b, t) in enumerate(segs[:80]):
    P(f"  {i:4d}  {a*hop/sr:9.3f}  {(b-a)*hop/sr:7.4f}  {'F2' if t else 'F1'}")

# ---- 2) 位串 ----
bits = "".join(str(t) for _, _, t in segs[1:-1])   # 去掉首尾可能被截断的段
P(f"\nbits (inner) len={len(bits)}")
P("bits: " + bits[:400])
P("\nrun-length encoded:")
rle = []
cur = bits[0]; c = 1
for ch in bits[1:]:
    if ch == cur: c += 1
    else: rle.append((cur, c)); cur = ch; c = 1
rle.append((cur, c))
P(" ".join(f"{k}x{v}" for k, v in rle[:120]))

# ---- 3) 相位检查（BPSK?） ----
P("\nphase per segment (deg, mod 360) first 60:")
for i, (a, b, t) in enumerate(segs[:60]):
    s0 = a*hop; s1 = b*hop
    if s1 - s0 < 200: continue
    seg = sig[s0:s1]
    f = F2 if t else F1
    mag, ang = goertzel(seg, f, sr)
    P(f"  {i:4d} tone={'F2' if t else 'F1'} mag={mag:12.1f} phase={math.degrees(ang):8.1f}")

OUT.close()
