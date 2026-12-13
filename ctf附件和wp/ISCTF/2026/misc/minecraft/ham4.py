import sys, os, wave
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\ham4.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

def load(path):
    w = wave.open(path, "rb"); sr = w.getframerate(); ch = w.getnchannels(); n = w.getnframes()
    raw = w.readframes(n); w.close()
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, sr

sig, sr = load(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav")
P("ham sr=%d n=%d dur=%.3f" % (sr, len(sig), len(sig)/sr))

F1, F2 = 1549.9102, 1901.5415

def ls_amp(x, sr, freqs):
    """最小二乘拟合多个正弦的幅度（含 DC），返回每个频率的幅度"""
    t = np.arange(len(x)) / sr
    cols = []
    for f in freqs:
        cols.append(np.sin(2*np.pi*f*t))
        cols.append(np.cos(2*np.pi*f*t))
    A = np.stack(cols, axis=1)
    coef, *_ = np.linalg.lstsq(A, x, rcond=None)
    amps = []
    for i in range(len(freqs)):
        s, c = coef[2*i], coef[2*i+1]
        amps.append(np.hypot(s, c))
    return amps

# 用 0.40 s 窗、0.05 s 步长，逐帧最小二乘拟合两个频率的幅度
win = int(0.40*sr); hop = int(0.05*sr)
T, A1, A2 = [], [], []
i = 0
while i + win <= len(sig):
    x = sig[i:i+win]
    a1, a2 = ls_amp(x, sr, [F1, F2])
    T.append(i/sr); A1.append(a1); A2.append(a2)
    i += hop
T = np.array(T); A1 = np.array(A1); A2 = np.array(A2)
P("frames=%d  win=0.40s hop=0.05s" % len(T))
P("A1: mean=%.5f  min=%.5f  max=%.5f" % (A1.mean(), A1.min(), A1.max()))
P("A2: mean=%.5f  min=%.5f  max=%.5f" % (A2.mean(), A2.min(), A2.max()))

# 关键检验：两个音是否同时存在？取 A1 最大的一帧，看 A2 是否也大
k = int(np.argmax(A1))
P("\nmax A1 frame: t=%.2f  A1=%.5f  A2=%.5f  ratio A2/A1=%.4f" % (T[k], A1[k], A2[k], A2[k]/A1[k]))
k = int(np.argmax(A2))
P("max A2 frame: t=%.2f  A1=%.5f  A2=%.5f  ratio A1/A2=%.4f" % (T[k], A1[k], A2[k], A1[k]/A2[k]))

# 二维直方图：把 (A1,A2) 归一化后做聚类统计
tot = A1 + A2
r1 = A1 / tot
P("\nr1 = A1/(A1+A2): mean=%.4f std=%.4f" % (r1.mean(), r1.std()))
hist, edges = np.histogram(r1, bins=20, range=(0, 1))
P("histogram of r1:")
for h, e in zip(hist, edges):
    P("   r1>=%.2f : %5d  %s" % (e, h, "#"*int(60*h/max(1,hist.max()))))

# 四象限量化：看 (A1,A2) 是否存在 4 个明显簇
q = np.zeros(len(T), dtype=int)
th1 = np.median(A1[A1 > 0.02]) if (A1 > 0.02).any() else 0.05
th2 = np.median(A2[A2 > 0.02]) if (A2 > 0.02).any() else 0.05
P("\nthresholds: A1>%.5f, A2>%.5f" % (th1, th2))
b1 = A1 > th1; b2 = A2 > th2
codes = b1.astype(int)*2 + b2.astype(int)
cnt = np.bincount(codes, minlength=4)
P("quadrant counts (bit1=A1on, bit0=A2on): 00=%d 01=%d 10=%d 11=%d" % (cnt[0], cnt[1], cnt[2], cnt[3]))

# 打印前 40 帧的实际数值，人工确认两音是否共存
P("\n--- first 40 frames raw ---")
for j in range(min(40, len(T))):
    P("  t=%7.2f  A1=%.5f  A2=%.5f  r1=%.4f" % (T[j], A1[j], A2[j], r1[j]))

P("\n--- 20 frames around max A1 ---")
for j in range(max(0, k-10), min(len(T), k+10)):
    P("  t=%7.2f  A1=%.5f  A2=%.5f  r1=%.4f" % (T[j], A1[j], A2[j], r1[j]))

np.save(r"D:\桌面\笔记\src\isctf\misc\minecraft\ham_A.npy", np.stack([T, A1, A2]))
OUT.close()
