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

W = 1000
H = len(starts) - 1
LOW, HIGH = 1500.0, 2350.0
img = np.zeros((H, W))
for r in range(H):
    s0 = starts[r] + 10
    for c in range(W):
        k = s0 + c
        if k >= N: break
        img[r, c] = np.clip((fi[k]-LOW)/(HIGH-LOW), 0, 1)

# 行内归一
img2 = np.zeros_like(img)
for r in range(H):
    lo, hi = np.percentile(img[r], 3), np.percentile(img[r], 99)
    img2[r] = img[r] if hi-lo < 1e-6 else np.clip((img[r]-lo)/(hi-lo), 0, 1)

base = Image.fromarray((img2*255).astype(np.uint8))
outs = {
    'r090': base.transpose(Image.ROTATE_90),
    'r090f': base.transpose(Image.ROTATE_90).transpose(Image.FLIP_LEFT_RIGHT),
    'r270': base.transpose(Image.ROTATE_270),
    'r270f': base.transpose(Image.ROTATE_270).transpose(Image.FLIP_LEFT_RIGHT),
}
for name, im in outs.items():
    im.resize((im.width, im.height), Image.NEAREST).save(
        r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\fax_%s.png' % name)
    print('saved fax_%s.png %dx%d' % (name, im.width, im.height))
