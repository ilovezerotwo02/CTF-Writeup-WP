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

W = 640; H = len(starts)-1
LOW, HIGH = 1500.0, 2350.0
img = np.zeros((H, W))
for r in range(H):
    s0 = starts[r] + 10
    step = 1000.0/W
    for c in range(W):
        k = int(s0 + c*step)
        if k >= N: break
        img[r, c] = np.clip((fi[k]-LOW)/(HIGH-LOW), 0, 1)

# 用全局二值化（文字是纯白/纯黑，背景灰）
sub = img[:, :150]
print('left-block stats: min=%.3f max=%.3f mean=%.3f' % (sub.min(), sub.max(), sub.mean()))
# 二值化：>0.55 视为亮
bw = (img > 0.62).astype(np.uint8)*255

base = Image.fromarray(bw)
variants = {
    'v0': base,
    'v1': base.transpose(Image.FLIP_LEFT_RIGHT),
    'v2': base.transpose(Image.FLIP_TOP_BOTTOM),
    'v3': base.transpose(Image.ROTATE_180),
}
for name, im in variants.items():
    im2 = im.crop((0, 0, 150, H)).resize((150*6, H*6), Image.NEAREST)
    im2.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\txt_%s.png' % name)
    print('saved txt_%s.png %dx%d' % (name, im2.width, im2.height))
