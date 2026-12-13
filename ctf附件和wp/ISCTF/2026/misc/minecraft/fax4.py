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
th = np.percentile(es, 99.5)

raw = []
i = 0
while i < nf:
    if es[i] > th:
        j = i
        while j+1 < nf and es[j+1] > th: j += 1
        raw.append(i + int(np.argmax(es[i:j+1])))
        i = j+1
    else:
        i += 1
# 合并间隔 < 300ms 的重复检测，保留最强
merged = []
for p in raw:
    if merged and p - merged[-1] < 300:
        if es[p] > es[merged[-1]]: merged[-1] = p
    else:
        merged.append(p)
print('raw=%d merged=%d' % (len(raw), len(merged)))
d = np.diff(merged)
print('merged intervals: min=%d max=%d mean=%.1f median=%.1f' % (d.min(), d.max(), d.mean(), np.median(d)))
q = np.round(d).astype(int)
u, c = np.unique(q, return_counts=True)
print('hist: ' + ', '.join('%d:%d' % (u[k], c[k]) for k in np.argsort(c)[::-1][:12]))
print('first 20 merged: ' + ' '.join(str(v) for v in merged[:20]))

# 用中位间隔做周期，首脉冲做相位
T = float(np.median(d))
t0 = merged[0]
print('T=%.1f ms  t0=%d ms' % (T, t0))

nrows = int((M - t0 - T)//T) + 1
print('rows=%d' % nrows)

LOW, HIGH = 1500.0, 2350.0
for W in (320, 384, 480, 512, 576, 640):
    img = np.zeros((nrows, W))
    step = T/W
    for r in range(nrows):
        s0 = t0 + r*T
        for col in range(W):
            k = int(s0 + col*step)
            if 0 <= k < M:
                img[r, col] = np.clip((fi[k]-LOW)/(HIGH-LOW), 0, 1)
    im = Image.fromarray((img*255).astype(np.uint8))
    im.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\g%d.png' % W)
    print('g%d.png %dx%d' % (W, im.width, im.height))
