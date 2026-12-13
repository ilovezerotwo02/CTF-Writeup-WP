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

# 一行 1002 ms；像素从 sync 之后 20ms 开始，到下一 sync 前 10ms
W = 960
H = len(starts) - 1
print('lines=%d' % H)
LOW, HIGH = 1500.0, 2350.0
img = np.full((H, W), 0, dtype=np.float64)
for r in range(H):
    s0 = starts[r] + 20
    for c in range(W):
        k = s0 + c
        if k >= N: break
        v = (fi[k]-LOW)/(HIGH-LOW)
        img[r, c] = np.clip(v, 0, 1)

# 每行独立拉伸对比（每行的 min/max 归一）
img2 = np.zeros_like(img)
for r in range(H):
    row = img[r]
    lo, hi = np.percentile(row, 5), np.percentile(row, 98)
    if hi-lo < 1e-6: img2[r] = row
    else: img2[r] = np.clip((row-lo)/(hi-lo), 0, 1)

def save(arr, name, scale=1, flip=False):
    im = Image.fromarray((np.clip(arr, 0, 1)*255).astype(np.uint8))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if scale != 1: im = im.resize((im.width*scale, im.height*scale), Image.NEAREST)
    p = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\%s.png' % name
    im.save(p); print('saved %s  %dx%d' % (name, im.width, im.height))

save(img,  'fax_a', 1)
save(img,  'fax_a_flip', 1, True)
save(img2, 'fax_b', 2)
save(img2, 'fax_b_flip', 2, True)

# 只取有内容的左侧 400 列放大
crop = img2[:, :400]
save(crop, 'fax_crop', 3)
save(crop, 'fax_crop_flip', 3, True)
