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
cl = []
i = 0
while i < nf:
    if mask[i]:
        j = i
        while j+1 < nf and (mask[j+1] or (j+2 < nf and mask[j+2] and es[j+1] > th*0.3)): j += 1
        cl.append(i + int(np.argmax(es[i:j+1])))
        i = j+1
    else:
        i += 1
mg = []
for p in cl:
    if mg and p - mg[-1] < 300:
        if es[p] > es[mg[-1]]: mg[-1] = p
    else:
        mg.append(p)
print('syncs=%d' % len(mg))

LOW, HIGH = 1500.0, 2350.0
nrows = len(mg)-1

for W in (733, 740, 750, 620, 660):
    img = np.zeros((nrows, W))
    for r in range(nrows):
        s0 = mg[r]; s1 = mg[r+1]
        step = (s1-s0)/1000.0      # 仍按 1000ms/行采样
        for c in range(W):
            k = int(s0 + c*step) + 12
            if 0 <= k < M:
                img[r, c] = np.clip((fi[k]-LOW)/(HIGH-LOW), 0, 1)
    bw = (img > 0.60).astype(np.uint8)*255
    Image.fromarray(bw).save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\n%d.png' % W)
    g = np.zeros_like(img)
    for r in range(nrows):
        lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99.5)
        g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0
    Image.fromarray((g*255).astype(np.uint8)).save(
        r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\ng%d.png' % W)
    print('n%d.png / ng%d.png  %dx%d' % (W, W, W, nrows))
