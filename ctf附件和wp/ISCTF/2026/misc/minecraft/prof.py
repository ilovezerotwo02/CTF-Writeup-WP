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

nrows = len(mg)-1
LOW, HIGH = 1500.0, 2350.0
W = 1000
img = np.zeros((nrows, W))
for r in range(nrows):
    s0 = mg[r]; s1 = mg[r+1]
    step = (s1-s0)/float(W)
    for c in range(W):
        k = int(s0 + c*step) + 12
        if 0 <= k < M:
            img[r, c] = np.clip((fi[k]-LOW)/(HIGH-LOW), 0, 1)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy', img)

bw = img > 0.60
# 横向剖面
colfrac = bw.mean(axis=0)
nz = np.where(colfrac > 0.02)[0]
print('cols with ink: %d  range [%d, %d]' % (len(nz), nz.min(), nz.max()))
# 打印每 25 列一个区块的墨量
print('\ncolumn ink profile (25-col bins):')
for b in range(0, W, 25):
    v = colfrac[b:b+25].mean()
    bar = '#'*int(v*200)
    print('  %4d-%4d  %.3f  %s' % (b, b+24, v, bar))

# 行剖面
rowfrac = bw.mean(axis=1)
rz = np.where(rowfrac > 0.02)[0]
print('\nrows with ink: %d  range [%d, %d]' % (len(rz), rz.min(), rz.max()))
segs = []
if len(rz):
    st = rz[0]; prev = rz[0]
    for v in rz[1:]:
        if v - prev > 2:
            segs.append((st, prev)); st = v
        prev = v
    segs.append((st, prev))
print('contiguous ink row-bands: %d' % len(segs))
for s in segs[:30]:
    print('   rows %d-%d (h=%d)' % (s[0], s[1], s[1]-s[0]+1))
