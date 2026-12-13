import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

def load(p):
    w = wave.open(p, 'rb'); n = w.getnframes(); ch = w.getnchannels()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype='<i2').astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, 44100

a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')
N = len(a)
fi = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\fi1ms.npy')
M = len(fi)

X = np.fft.rfft(a); fq = np.fft.rfftfreq(N, 1/sr)
x = np.fft.irfft(X*((fq >= 1150) & (fq <= 1265)).astype(float), N)
hop = 44
nf = N//hop
es = np.array([np.sqrt((x[k*hop:(k+1)*hop]**2).mean()) for k in range(nf)])
th = 18000.0
mask = es > th
# 聚类：间隔 < 50 ms 合并
clusters = []
i = 0
while i < nf:
    if mask[i]:
        j = i
        while j+1 < nf and (mask[j+1] or (j+2 < nf and mask[j+2] and es[j+1] > th*0.3)): j += 1
        clusters.append(i + int(np.argmax(es[i:j+1])))
        i = j+1
    else:
        i += 1
# 二次合并 <300ms
mg = []
for p in clusters:
    if mg and p - mg[-1] < 300:
        if es[p] > es[mg[-1]]: mg[-1] = p
    else:
        mg.append(p)
print('clusters=%d' % len(mg))
d = np.diff(mg)
print('intervals: min=%d max=%d mean=%.2f median=%.1f' % (d.min(), d.max(), d.mean(), np.median(d)))
q = np.round(d).astype(int)
u, c = np.unique(q, return_counts=True)
print('hist top: ' + ', '.join('%d:%d' % (u[k], c[k]) for k in np.argsort(c)[::-1][:10]))

# 拟合线性网格 t = t0 + k*T
ks = np.arange(len(mg))
A = np.stack([ks, np.ones(len(ks))], axis=1)
(T, t0), res_, *_ = np.linalg.lstsq(A, np.array(mg, float), rcond=None)
pred = t0 + T*ks
err = np.array(mg) - pred
print('\nfit: T=%.4f ms  t0=%.2f ms  resid std=%.2f ms  max|err|=%.1f ms' %
      (T, t0, err.std(), np.abs(err).max()))
print('first 10 err: ' + ' '.join('%.1f' % e for e in err[:10]))

nrows = len(mg)-1
LOW, HIGH = 1500.0, 2350.0
for W in (512, 640, 800):
    img = np.zeros((nrows, W))
    for r in range(nrows):
        s0 = mg[r]; s1 = mg[r+1]
        step = (s1-s0)/float(W)
        for col in range(W):
            k = int(s0 + col*step) + 12   # 跳过同步头
            if 0 <= k < M:
                img[r, col] = np.clip((fi[k]-LOW)/(HIGH-LOW), 0, 1)
    bw = (img > 0.60)
    Image.fromarray((bw*255).astype(np.uint8)).save(
        r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\q%d.png' % W)
    print('q%d.png %dx%d  textrows=%d' % (W, W, nrows, int((bw.mean(axis=1) > 0.03).sum())))
