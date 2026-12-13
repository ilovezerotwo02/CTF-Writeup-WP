import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets'

# ---------- 1. 读 wav ----------
w = wave.open(P + r'\ham.wav', 'rb')
sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
raw = w.readframes(n); w.close()
a = np.frombuffer(raw, dtype='<i2').astype(np.float64)
if ch == 2: a = a.reshape(-1, 2).mean(axis=1)
N = len(a)
print('sr=%d n=%d dur=%.2fs' % (sr, N, N / sr))

# ---------- 2. 带通 1000-2600 + 解析信号（FFT 法） ----------
X = np.fft.rfft(a)
fq = np.fft.rfftfreq(N, 1.0 / sr)
X[(fq < 1000) | (fq > 2600)] = 0
h = np.zeros(N); h[0] = 1; h[1:N//2] = 2; h[N//2] = 1
ana = np.fft.ifft(np.fft.rfft(np.fft.irfft(X, N)) * h)  # 解析信号
ph = np.unwrap(np.angle(ana))
fi = np.gradient(ph) * sr / (2 * np.pi)
# 1 ms 抽取
DEC = 44
m = N // DEC
fi1 = fi[:m*DEC].reshape(m, DEC).mean(axis=1)
print('fi1: len=%d min=%.1f max=%.1f p1=%.1f p50=%.1f p99=%.1f'
      % (len(fi1), fi1.min(), fi1.max(), np.percentile(fi1,1),
         np.percentile(fi1,50), np.percentile(fi1,99)))

# ---------- 3. 找行周期：垂直相干性 ----------
def norm_rows(X):
    lo = np.percentile(X, 2, axis=1, keepdims=True)
    hi = np.percentile(X, 99, axis=1, keepdims=True)
    return np.clip((X - lo) / np.maximum(hi - lo, 1e-6), 0, 1)

best = []
for Pp in range(300, 1201):
    H = len(fi1) // Pp
    if H < 60: continue
    Z = norm_rows(fi1[:H*Pp].reshape(H, Pp).astype(np.float64))
    # 行间相关系数均值（去均值后）
    Zc = Z - Z.mean(axis=1, keepdims=True)
    den = np.sqrt((Zc**2).sum(axis=1))
    den[den == 0] = 1e-9
    Zn = Zc / den[:, None]
    r_adj = float((Zn[:-1] * Zn[1:]).sum(axis=1).mean())
    # 垂直锐度：行间差的能量 / 列间差的能量
    dv = float(np.abs(np.diff(Z, axis=0)).mean())
    dh = float(np.abs(np.diff(Z, axis=1)).mean())
    best.append((r_adj, Pp, H, dv / max(dh, 1e-9)))

best.sort(reverse=True)
print('\n=== top 15 by row-to-row correlation ===')
print('  r_adj     P    H   dv/dh')
for r_adj, Pp, H, ratio in best[:15]:
    print('%8.4f %5d %4d  %6.3f' % (r_adj, Pp, H, ratio))

# 参照：已知 1002
for cand in (334, 367, 501, 668, 734, 1002):
    for r_adj, Pp, H, ratio in best:
        if Pp == cand:
            print('ref P=%4d  H=%3d  r_adj=%.4f  dv/dh=%.3f' % (Pp, H, r_adj, ratio))
            break
