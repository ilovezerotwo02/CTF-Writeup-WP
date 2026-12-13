import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from collections import Counter

def load(p):
    w = wave.open(p, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype='<i2').astype(np.float64) if sw == 2 else np.frombuffer(d, dtype='<i4').astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, 44100

a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')
F1, F2 = 1549.9, 1901.5
hop = 22; win = 132
nf = (len(a)-win)//hop
n = np.arange(win)
c1 = np.exp(-2j*np.pi*F1*n/sr); c2 = np.exp(-2j*np.pi*F2*n/sr)
hann = np.hanning(win)
e1 = np.zeros(nf); e2 = np.zeros(nf)
for i in range(nf):
    seg = a[i*hop:i*hop+win]*hann
    e1[i] = abs((seg*c1).sum()); e2[i] = abs((seg*c2).sum())
ratio = (e1-e2)/np.maximum(e1+e2, 1e-9)
bit = (ratio > 0).astype(np.uint8)
fs = sr/hop

chg = np.flatnonzero(np.diff(bit))+1
st = np.concatenate(([0], chg)); en = np.concatenate((chg, [len(bit)]))
durs = en-st
val = bit[st]

# 找 489ms 分隔点
seps = np.flatnonzero((durs >= 400) & (durs <= 550))
print('separators=%d' % len(seps))
print('sep times (first 40): ' + ' '.join('%.2f' % (st[i]/fs) for i in seps[:40]))

# 打印 102-138 区间第 2、3 个 sep 之间的完整 run 序列
print('\n=== frames between separators in 102-138 ===')
cnt = 0
for k in range(len(seps)-1):
    i0, i1 = seps[k], seps[k+1]
    t0 = st[i0]/fs
    if not (102 <= t0 < 138): continue
    if cnt >= 4: break
    cnt += 1
    print('\n--- frame %d: t=%.3f  runs=%d ---' % (k, t0, i1-i0))
    parts = []
    for i in range(i0, i1+1):
        parts.append('%d:%d' % (val[i], round(durs[i]/fs*1000)))
    print('  ' + ' '.join(parts))
