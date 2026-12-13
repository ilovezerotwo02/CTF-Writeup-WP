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
hop = 22   # 0.5 ms
win = 132  # 3 ms
nf = (len(a)-win)//hop
n = np.arange(win)
c1 = np.exp(-2j*np.pi*F1*n/sr); c2 = np.exp(-2j*np.pi*F2*n/sr)
hann = np.hanning(win)
e1 = np.zeros(nf); e2 = np.zeros(nf)
for i in range(nf):
    seg = a[i*hop:i*hop+win]*hann
    e1[i] = abs((seg*c1).sum()); e2[i] = abs((seg*c2).sum())
ratio = (e1-e2)/np.maximum(e1+e2, 1e-9)
bit = (ratio > 0).astype(np.uint8)   # 1 = F1(1550)
fs = sr/hop
print('frames=%d rate=%.1f Hz (%0.3f ms) F1frac=%.4f' % (nf, fs, 1000/fs, bit.mean()))

chg = np.flatnonzero(np.diff(bit))+1
st = np.concatenate(([0], chg)); en = np.concatenate((chg, [len(bit)]))
v = bit[st]; d = en-st
print('runs=%d' % len(v))

# 在 fast 区间统计 run 长度（以 ms 计）
for (t0, t1, nm) in [(60,92,'60-92'), (102,138,'102-138'), (148,180,'148-180'), (0,55,'0-55 idle')]:
    sel = (st/fs >= t0) & (st/fs < t1)
    dd = d[sel]
    ms = np.round(dd/fs*1000).astype(int)
    c = Counter(ms.tolist())
    tot = len(ms)
    print('\n--- %s: runs=%d ---' % (nm, tot))
    print('  ms:count (top 15): ' + ', '.join('%d:%d' % (k, n_) for k, n_ in c.most_common(15)))
    # 累计分布
    for q in (10, 25, 50, 75, 90, 99):
        print('  p%d = %.1f ms' % (q, np.percentile(ms, q)))
