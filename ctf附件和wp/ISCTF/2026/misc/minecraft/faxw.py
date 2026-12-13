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

X = np.fft.rfft(a); fq = np.fft.rfftfreq(N, 1/sr)
x = np.fft.irfft(X*((fq >= 1150) & (fq <= 1265)).astype(float), N)
hop = 44
nf = N//hop
es = np.array([np.sqrt((x[k*hop:(k+1)*hop]**2).mean()) for k in range(nf)])
th = np.percentile(es, 99.0)
starts = []
i = 0
while i < nf:
    if es[i] > th:
        j = i
        while j+1 < nf and es[j+1] > th: j += 1
        starts.append(i + int(np.argmax(es[i:j+1])))
        i = j+1
    else:
        i += 1
print('lines=%d' % (len(starts)-1))

LOW, HIGH = 1500.0, 2350.0
H = len(starts)-1
for W in (480, 500, 512, 540, 576, 600, 640, 720):
    img = np.zeros((H, W))
    for r in range(H):
        s0 = starts[r] + 10
        step = 1000.0/W
        for c in range(W):
            k = int(s0 + c*step)
            if k >= N: break
            img[r, c] = np.clip((fi[k]-LOW)/(HIGH-LOW), 0, 1)
    img2 = np.zeros_like(img)
    for r in range(H):
        lo, hi = np.percentile(img[r], 3), np.percentile(img[r], 99)
        img2[r] = img[r] if hi-lo < 1e-6 else np.clip((img[r]-lo)/(hi-lo), 0, 1)
    im = Image.fromarray((img2*255).astype(np.uint8))
    im.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\w%d.png' % W)
    print('w%d saved %dx%d' % (W, im.width, im.height))
