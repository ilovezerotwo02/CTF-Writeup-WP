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
fs = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\fa1ms.npy')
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
merged = []
for p in raw:
    if merged and p - merged[-1] < 300:
        if es[p] > es[merged[-1]]: merged[-1] = p
    else:
        merged.append(p)
print('sync lines = %d' % len(merged))

LOW, HIGH = 1500.0, 2350.0

def build(W, t_start_off=10, t_end=None):
    rows = len(merged) - 1
    img = np.zeros((rows, W))
    for r in range(rows):
        s0 = merged[r] + t_start_off
        s1 = merged[r+1]
        span = (s1 - s0) if t_end is None else t_end
        step = span/float(W)
        for c in range(W):
            k = int(s0 + c*step)
            if 0 <= k < M:
                img[r, c] = np.clip((fi[k]-LOW)/(HIGH-LOW), 0, 1)
    return img

for W in (480, 512, 576, 640, 720, 800):
    img = build(W)
    # 二值
    bw = (img > 0.60).astype(np.uint8)*255
    Image.fromarray(bw).save(
        r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\p%d.png' % W)
    # 灰度版
    g = np.zeros_like(img)
    for r in range(img.shape[0]):
        lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
        g[r] = img[r] if hi-lo < 1e-6 else np.clip((img[r]-lo)/(hi-lo), 0, 1)
    Image.fromarray((g*255).astype(np.uint8)).save(
        r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\pg%d.png' % W)
    print('p%d.png / pg%d.png  %dx%d' % (W, W, W, img.shape[0]))
