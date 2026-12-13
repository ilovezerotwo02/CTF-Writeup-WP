import numpy as np, wave, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

P = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav"

def load(p):
    w = wave.open(p, "rb")
    ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    raw = w.readframes(n)
    w.close()
    if sw == 2:
        a = np.frombuffer(raw, dtype="<i2").astype(np.float64)
    else:
        a = np.frombuffer(raw, dtype="<i4").astype(np.float64)
    if ch > 1:
        a = a[:len(a)//ch*ch].reshape(-1, ch).mean(axis=1)
    return a, sr

a, sr = load(P)
print("samples:", len(a), "sr:", sr, "dur:", len(a)/sr)

F1, F2 = 1549.9102, 1901.5415
win = int(0.100 * sr)          # 100 ms 窗
hop = int(0.010 * sr)          # 10 ms 步
n = (len(a) - win) // hop
print("frames:", n)

t = np.arange(win) / sr
c1, s1 = np.cos(2*np.pi*F1*t), np.sin(2*np.pi*F1*t)
c2, s2 = np.cos(2*np.pi*F2*t), np.sin(2*np.pi*F2*t)

# 每帧同时拟合两个载波，取复幅度（相位）
rows = []
for i in range(n):
    seg = a[i*hop: i*hop+win]
    M = np.stack([c1, s1, c2, s2], axis=1)
    coef, *_ = np.linalg.lstsq(M, seg, rcond=None)
    z1 = complex(coef[0], -coef[1])   # A1 e^{j phi1}
    z2 = complex(coef[2], -coef[3])
    dphi = np.angle(z2) - np.angle(z1)
    rows.append((abs(z1), abs(z2), dphi))

A1 = np.array([r[0] for r in rows])
A2 = np.array([r[1] for r in rows])
DP = np.array([r[2] for r in rows])
dom = np.where(A1 > A2, 0, 1)          # 主导载波
amp = np.maximum(A1, A2)
print("dominant: F1=%d frames, F2=%d frames" % ((dom == 0).sum(), (dom == 1).sum()))

# 只在幅度足够大的帧上看相位差
mask = amp > np.percentile(amp, 50)
dp = DP[mask]
print("frames with amp>p50:", len(dp))
print("dphi min/max:", dp.min(), dp.max())

# 相位差直方图（36 个 10 度桶）
hist, edges = np.histogram(dp, bins=36, range=(-np.pi, np.pi))
tot = hist.sum()
print("\n== dphi histogram (deg bucket -> %) ==")
for k in range(36):
    lo = np.degrees(edges[k])
    bar = "#" * int(60 * hist[k] / max(1, hist.max()))
    print("  %7.1f .. %7.1f  %6.2f%%  %s" % (lo, np.degrees(edges[k+1]), 100.0*hist[k]/tot, bar))

# 圆统计：如果相位完全随机，R 接近 0
R = abs(np.mean(np.exp(1j*dp)))
print("\ncircular R (0=uniform, 1=single value): %.4f" % R)

# 用 2 簇 / 4 簇量化看是否稳定
for k in (2, 4):
    ang = np.angle(np.exp(1j*dp))
    cen = np.linspace(-np.pi, np.pi, k, endpoint=False)
    for _ in range(30):
        idx = np.argmin(np.abs(np.angle(np.exp(1j*(ang[:, None] - cen[None, :])))), axis=1)
        for j in range(k):
            if (idx == j).any():
                cen[j] = np.angle(np.mean(np.exp(1j*ang[idx == j])))
    resid = np.angle(np.exp(1j*(ang - cen[idx])))
    print("k=%d  rms residual = %.4f rad   cluster sizes = %s" %
          (k, np.sqrt((resid**2).mean()), np.bincount(idx, minlength=k).tolist()))
