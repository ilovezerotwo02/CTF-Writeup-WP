import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

def uniform_filter1d(a, k):
    """简单滑动平均（替代 scipy），边界用 edge 填充"""
    if k <= 1:
        return a.astype(np.float64)
    pad = k // 2
    ap = np.pad(a.astype(np.float64), (pad, k-1-pad), mode='edge')
    c = np.cumsum(np.insert(ap, 0, 0.0))
    return (c[k:] - c[:-k]) / k

WAV = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav'
OUT = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'

w = wave.open(WAV, 'rb')
sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
raw = w.readframes(n); w.close()
x = np.frombuffer(raw, dtype='<i2').astype(np.float64)
if ch > 1: x = x.reshape(-1, ch).mean(axis=1)
N = len(x)
print('sr', sr, 'n', N, 'dur %.3f' % (N/sr))

# 1) 带通 1000-2600 + 解析信号 + 瞬时频率（原始采样率）
X = np.fft.rfft(x)
fq = np.fft.rfftfreq(N, 1.0/sr)
M = ((fq >= 1000) & (fq <= 2600)).astype(float)
M = M * 2.0                       # 关键：rfft 下正频率翻倍才是解析信号
M[0] = 0.0
if N % 2 == 0:
    M[-1] = 1.0                   # Nyquist 不翻倍
ana = np.fft.irfft(X * M, N)
amp = np.abs(ana)
ph = np.unwrap(np.angle(ana))
fi = np.gradient(ph) * sr / (2*np.pi)
# 平滑 21 采样 = 0.476 ms，保留细节同时压噪
fi_s = uniform_filter1d(fi, 21)
print('fi: min %.1f max %.1f mean %.1f' % (fi_s.min(), fi_s.max(), fi_s.mean()))

# 2) 同步头（1150-1265 带能量，1 ms 网格）
Ms = ((fq >= 1150) & (fq <= 1265)).astype(float) * 2.0
Ms[0] = 0.0
if N % 2 == 0:
    Ms[-1] = 1.0
syn = np.fft.irfft(X * Ms, N)
hop = int(0.001*sr)
es = np.convolve(np.abs(syn), np.ones(hop)/hop, mode='same')[::hop]
th = np.percentile(es, 98)
idx = np.where(es > th)[0]
groups, cur = [], [idx[0]]
for i in idx[1:]:
    if i - cur[-1] <= 300: cur.append(i)
    else: groups.append(cur); cur = [i]
groups.append(cur)
syncs = [int(np.mean(g)) for g in groups if len(g) >= 1]
print('syncs', len(syncs), 'th %.1f' % th)

# 3) 每行 733 列，按行内实际采样区间做平均
COL = 733
rows = []
for k in range(len(syncs)-1):
    s0 = syncs[k]*hop
    T = (syncs[k+1]-syncs[k])*hop          # 该行实际采样数
    vals = np.empty(COL)
    for c in range(COL):
        a = s0 + int(c*T/COL); b = s0 + int((c+1)*T/COL)
        if b <= a: b = a+1
        vals[c] = fi_s[a:b].mean()
    rows.append(vals)
img = np.array(rows)
print('img', img.shape)

np.save(OUT + r'\fi_hi.npy', img)

# 4) 灰度映射 + 行内归一
LOW, HIGH = 1500.0, 2350.0
g = np.clip((img - LOW) / (HIGH - LOW), 0, 1)
g2 = np.zeros_like(g)
for r in range(g.shape[0]):
    lo, hi = np.percentile(g[r], 2), np.percentile(g[r], 99)
    g2[r] = np.clip((g[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

# 5) 双副本平均（若存在 734 偏移副本）
R, C = g2.shape
if C > 754:
    A = g2[:, :220]; B = g2[:, 734:954]
    best, boff = 1e9, 734
    for off in range(726, 742):
        if off+220 <= C:
            d = np.abs(g2[:, :220] - g2[:, off:off+220]).mean()
            if d < best: best, boff = d, off
    print('best offset %d diff %.4f' % (boff, best))

def save(name, r0, r1, c0, c1, k):
    A = g2[r0:r1, c0:c1]
    b = (np.clip((A-0.2)/0.6, 0, 1)*255).astype(np.uint8)
    Image.fromarray(b).resize(((c1-c0)*k, (r1-r0)*k), Image.LANCZOS).save(OUT + '\\%s.png' % name)
    print('saved %s.png' % name)

save('hq_full', 40, 200, 0, 260, 8)
save('hq_L2tail', 96, 140, 170, 215, 28)
save('hq_L3On', 140, 190, 115, 175, 28)

# 6) 像素级 ASCII（阈值 0.5），重点看两个高字形与 O
def dump(tag, r0, r1, c0, c1):
    print('\n=== %s r%d..%d c%d..%d ===' % (tag, r0, r1-1, c0, c1-1))
    print('     ' + ''.join(str((c//10) % 10) for c in range(c0, c1)))
    print('     ' + ''.join(str(c % 10) for c in range(c0, c1)))
    for r in range(r0, r1):
        line = ''
        for c in range(c0, c1):
            v = g2[r, c]
            line += '#' if v > 0.7 else ('+' if v > 0.5 else ('-' if v > 0.3 else '.'))
        print('%3d  %s' % (r, line))

dump('L2 tail ll', 98, 136, 178, 214)
dump('L3 O n', 148, 182, 118, 176)
dump('L1 Part3', 55, 96, 8, 140)
