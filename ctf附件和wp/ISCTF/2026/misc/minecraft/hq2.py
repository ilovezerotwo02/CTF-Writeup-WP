import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

WAV = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav'
OUT = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'

w = wave.open(WAV, 'rb')
sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
x = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float64)
w.close()
if ch > 1: x = x.reshape(-1, ch).mean(axis=1)
N = len(x)
print('sr', sr, 'N', N, 'dur %.3f s' % (N/sr))

X = np.fft.rfft(x)
fq = np.fft.rfftfreq(N, 1.0/sr)

# --- 带通 1000-2600（实信号） ---
bp = ((fq >= 1000) & (fq <= 2600)).astype(float)
y = np.fft.irfft(X * bp, N)

# --- 复下变频到 0 Hz，再抽取 ---
F0 = 1800.0
DEC = 10
t = np.arange(N, dtype=np.float64) / sr
z = y * np.exp(-2j*np.pi*F0*t)
# boxcar 抗混叠（长度 DEC，零点在 sr/DEC=4410 Hz）
k = np.ones(DEC)/DEC
zr = np.convolve(z.real, k, mode='same')
zi = np.convolve(z.imag, k, mode='same')
z = (zr + 1j*zi)[::DEC]
sr2 = sr/DEC
print('decimated: n=%d sr2=%.1f' % (len(z), sr2))

# --- 瞬时频率 ---
ph = np.unwrap(np.angle(z))
fi = np.gradient(ph) * sr2 / (2*np.pi) + F0
print('fi: min %.1f max %.1f mean %.1f  p1 %.1f p99 %.1f'
      % (fi.min(), fi.max(), fi.mean(), np.percentile(fi,1), np.percentile(fi,99)))

h, e = np.histogram(fi, bins=60, range=(1000, 2600))
tot = h.sum()
print('\n=== fi histogram (1000-2600, 26.7 Hz bins) ===')
for i in range(60):
    if h[i] > tot*0.002:
        print('  %6.1f-%6.1f  %7d  %5.2f%%  %s'
              % (e[i], e[i+1], h[i], 100*h[i]/tot, '#'*int(60*h[i]/h.max())))

# --- 同步头 ---
sb = ((fq >= 1150) & (fq <= 1265)).astype(float)
syn = np.abs(np.fft.irfft(X * sb, N))
hop = int(0.001*sr)
es = np.convolve(syn, np.ones(hop)/hop, mode='same')[::hop]
th = np.percentile(es, 98)
idx = np.where(es > th)[0]
groups, cur = [], [idx[0]]
for i in idx[1:]:
    if i - cur[-1] <= 300: cur.append(i)
    else: groups.append(cur); cur = [i]
groups.append(cur)
syncs = [int(np.mean(g)) for g in groups]
print('\nsyncs %d  th %.1f' % (len(syncs), th))
if len(syncs) > 1:
    d = np.diff(syncs)
    print('sync interval: median %d ms  min %d  max %d' % (np.median(d), d.min(), d.max()))

# --- 逐行按实际周期重采样成 733 列 ---
COL = 733
rows = []
for k in range(len(syncs)-1):
    s0 = syncs[k]*hop
    T = (syncs[k+1]-syncs[k])*hop
    idxs = (s0 + np.arange(COL) * (T/COL)).astype(int)
    idxs = np.clip(idxs, 0, len(fi)-1)
    rows.append(fi[idxs])
img = np.array(rows)
np.save(OUT + r'\fi_hq.npy', img)
print('img', img.shape)

LOW, HIGH = 1500.0, 2350.0
g = np.clip((img - LOW)/(HIGH - LOW), 0, 1)
g2 = np.zeros_like(g)
for r in range(g.shape[0]):
    lo, hi = np.percentile(g[r], 1), np.percentile(g[r], 99)
    g2[r] = np.clip((g[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0
np.save(OUT + r'\g_hq.npy', g2)

# --- 双副本对齐平均 ---
best, boff = 1e9, None
for off in range(720, 750):
    if off + 240 <= COL:
        d = np.abs(g2[:, :240] - g2[:, off:off+240]).mean()
        if d < best: best, boff = d, off
print('best offset %s diff %.4f' % (boff, best))
if boff:
    A = g2[:, :240]; B = g2[:, boff:boff+240]
    g3 = g2.copy()
    g3[:, :240] = 0.5*(A+B)
else:
    g3 = g2

def save(name, r0, r1, c0, c1, k):
    A = g3[r0:r1, c0:c1]
    b = (np.clip((A-0.15)/0.7, 0, 1)*255).astype(np.uint8)
    Image.fromarray(b).resize(((c1-c0)*k, (r1-r0)*k), Image.NEAREST).save(OUT + '\\%s.png' % name)
    print('saved %s.png  %dx%d x%d' % (name, c1-c0, r1-r0, k))

save('q_full', 40, 200, 0, 250, 8)
save('q_L2tail', 96, 140, 165, 220, 26)
save('q_L3On', 140, 190, 110, 180, 26)

# --- 右侧灰白带是否编码：每行 cols 300-700 的中位数 ---
if COL > 700:
    band = np.median(g2[:, 300:700], axis=1)
    print('\n=== right band median per row (first 40) ===')
    print(' '.join('%.2f' % v for v in band[:40]))
    b = (band > 0.75).astype(int)
    print('bits:', ''.join(str(v) for v in b))
    # 打包成字节
    bs = ''
    for i in range(0, len(b)-7, 8):
        v = int(''.join(str(c) for c in b[i:i+8]), 2)
        bs += chr(v) if 32 <= v < 127 else '.'
    print('bytes:', bs)
