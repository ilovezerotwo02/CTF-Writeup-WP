import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def load(p):
    w = wave.open(p, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    d = w.readframes(n); w.close()
    if sw == 2: a = np.frombuffer(d, dtype='<i2').astype(np.float64)
    elif sw == 4: a = np.frombuffer(d, dtype='<i4').astype(np.float64)
    else: a = (np.frombuffer(d, dtype=np.uint8).astype(np.float64) - 128) * 256
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, w.getframerate() if False else 44100

a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')
print('n=%d sr=%d dur=%.3f' % (len(a), sr, len(a)/sr))

# 1ms 全带能量包络（用绝对值均值，避免平方把峰值拉太开）
hop = int(0.001*sr)   # 44
nf = len(a)//hop
env = np.abs(a[:nf*hop]).reshape(nf, hop).mean(axis=1)
t = np.arange(nf)*0.001
print('env frames=%d max=%.1f mean=%.1f' % (nf, env.max(), env.mean()))

# 直方图看是否是双峰（OOK 特征）
h, edges = np.histogram(env, bins=40)
print('env hist:')
for i in range(40):
    if h[i] > nf*0.001:
        print('  %.4f-%.4f : %d (%.2f%%)' % (edges[i], edges[i+1], h[i], 100*h[i]/nf))

# Otsu
def otsu(x, nb=256):
    hi = x.max(); lo = x.min()
    hist, be = np.histogram(x, bins=nb, range=(lo, hi))
    hist = hist.astype(np.float64)
    p = hist/hist.sum()
    c = np.cumsum(p); m = np.cumsum(p*((be[:-1]+be[1:])/2))
    mt = m[-1]
    den = c*(1-c)
    den[den == 0] = 1e-12
    sb = (mt*c - m)**2/den
    k = int(np.argmax(sb))
    return (be[k]+be[k+1])/2

th = otsu(env)
print('otsu th = %.2f' % th)
bits = (env > th).astype(np.int8)
print('ones frac = %.4f' % bits.mean())

# runs
chg = np.flatnonzero(np.diff(bits)) + 1
starts = np.concatenate(([0], chg))
ends = np.concatenate((chg, [len(bits)]))
vals = bits[starts]
durs = ends - starts
print('runs = %d' % len(vals))

from collections import Counter
c = Counter(durs.tolist())
print('top durations (ms):count')
for d, n in c.most_common(25):
    print('  %4d : %d' % (d, n))

# 只保留 >=3ms 的 run（去抖），重画
keep = durs >= 3
print('\nruns >=3ms: %d (on=%d)' % (keep.sum(), (vals[keep]==1).sum()))
c2 = Counter(durs[keep].tolist())
print('top durations >=3ms:')
for d, n in c2.most_common(20):
    print('  %4d : %d' % (d, n))

# 打印 60-66s 的 run 明细
print('\n--- runs in 60-66 s (>=3ms) ---')
for v, s, d in zip(vals, starts, durs):
    ts = s*0.001
    if 60 <= ts <= 66 and d >= 3:
        print('%.3f %d %d' % (ts, v, d))
