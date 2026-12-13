import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

fi = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\fi1ms.npy')   # 1 ms 瞬时频率
fa = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\fa1ms.npy')   # 1 ms 幅度
N = len(fi)
print('fi len=%d (ms)' % N)

# 用 1200Hz 幅度找每行同步头（重新算 1150-1260 带能量）
import wave
def load(p):
    w = wave.open(p, 'rb'); n = w.getnframes(); ch = w.getnchannels()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype='<i2').astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, 44100
a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')

X = np.fft.rfft(a); fq = np.fft.rfftfreq(len(a), 1/sr)
x = np.fft.irfft(X*((fq >= 1150) & (fq <= 1265)).astype(float), len(a))
hop = 44
nf = len(a)//hop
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
print('sync count=%d' % len(starts))

# 建图：每行 = 从 sync 起 1000ms，取 900 个采样点（跳过同步头 60ms）
W = 900; H = len(starts)-1
img = np.zeros((H, W), dtype=np.uint8)
LOW, HIGH = 1500.0, 2300.0
for r in range(H):
    s0 = starts[r] + 60
    for c in range(W):
        k = s0 + c
        if k >= N: break
        v = fi[k]
        v = (v - LOW)/(HIGH - LOW)
        img[r, c] = int(np.clip(v, 0, 1)*255)
Image.fromarray(img).save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\fax_raw.png')
print('saved fax_raw.png  %dx%d' % (W, H))

# 三种方向都存一份放大版
for name, im in (('fax_v', Image.fromarray(img)),
                 ('fax_rot90', Image.fromarray(img).rotate(90, expand=True)),
                 ('fax_rot270', Image.fromarray(img).rotate(270, expand=True))):
    im.resize((im.width*2, im.height*2), Image.LANCZOS).save(
        r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\%s.png' % name)
print('saved fax_v / fax_rot90 / fax_rot270')
