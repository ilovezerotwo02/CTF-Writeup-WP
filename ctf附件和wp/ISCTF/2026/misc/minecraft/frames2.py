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
print('rate=%.1f fps  F1frac=%.4f' % (fs, bit.mean()))

chg = np.flatnonzero(np.diff(bit))+1
st = np.concatenate(([0], chg)); en = np.concatenate((chg, [len(bit)]))
durs = en-st
val = bit[st]
tst = st/fs
dms = durs/fs*1000

# 长段 = 分隔符 (>400 ms = >801 帧)
LONG = 400
seps = np.flatnonzero(dms >= LONG)
print('long segs (>=400ms) = %d' % len(seps))
print('their times/durs/vals:')
for i in seps[:50]:
    print('  %.3f  v=%d  %dms' % (tst[i], val[i], round(dms[i])))

# 以长段为分隔，把 fast 区切成「帧」
print('\n=== FRAMES (between long segs) ===')
fid = 0
prev_end = None
for i, idx in enumerate(seps):
    t = tst[idx]
    if 55 <= t <= 185:
        # 该长段之前的短段组
        j = idx-1
        grp = []
        while j >= 0 and dms[j] < LONG:
            grp.append(j); j -= 1
        grp.reverse()
        if grp and tst[grp[0]] >= 55:
            fid += 1
            s = ' '.join('%d:%d' % (val[g], round(dms[g])) for g in grp)
            print('\n[F%d] ends at %.3f  n=%d' % (fid, t, len(grp)))
            print('  ' + s)
