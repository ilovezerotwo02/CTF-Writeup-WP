import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from collections import Counter

r = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\hi_r.npy')
t = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\hi_t.npy')

# 双峰阈值（用 log 空间的 Otsu）
lr = np.log10(np.maximum(r, 1e-5))
def otsu(x, nb=256):
    hist, be = np.histogram(x, bins=nb)
    hist = hist.astype(np.float64); p = hist/hist.sum()
    c = np.cumsum(p); mid = (be[:-1]+be[1:])/2
    m = np.cumsum(p*mid); mt = m[-1]
    den = c*(1-c); den[den == 0] = 1e-12
    sb = (mt*c-m)**2/den
    k = int(np.argmax(sb)); return (be[k]+be[k+1])/2

th = otsu(lr)
print('otsu log10 ratio th = %.4f -> ratio %.4f' % (th, 10**th))
bits = (lr > th).astype(np.int8)
print('frames=%d ones=%d frac=%.4f' % (len(bits), bits.sum(), bits.mean()))

hop_s = t[1]-t[0]
print('hop=%.5f s (%.2f ms)' % (hop_s, hop_s*1000))

chg = np.flatnonzero(np.diff(bits))+1
st = np.concatenate(([0], chg)); en = np.concatenate((chg, [len(bits)]))
v = bits[st]; d = en-st
print('runs=%d' % len(v))
c = Counter(d.tolist())
print('run len (frames):count')
for k, n in c.most_common(20):
    print('  %4d (%.1f ms) : %d' % (k, k*hop_s*1000, n))
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\burst_bits.npy', bits)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\burst_v.npy', v)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\burst_d.npy', d)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\burst_st.npy', st)

print('\n--- first 80 runs ---')
for i in range(min(80, len(v))):
    print('%.3f v=%d len=%d (%.1fms)' % (t[st[i]], v[i], d[i], d[i]*hop_s*1000))
