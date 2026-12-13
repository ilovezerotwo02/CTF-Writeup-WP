import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
img = np.load(P + r'\faximg.npy')
R, C = img.shape
g = np.zeros_like(img)
for r in range(R):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0
W = 733; OV = C - 734
M = np.zeros((R, W))
M[:, :OV] = 0.5*(g[:, :OV] + g[:, 734:734+OV])
M[:, OV:W] = g[:, OV:W]

# 1) 全局结构图：4x6 块平均，看整页有没有别的内容
print('=== global 4x6 block mean (rows x 6 cols) ===')
bs_r, bs_c = 4, 6
print('     ' + ''.join('%-6d' % c for c in range(0, W, bs_c*10)))
for r0 in range(0, R, bs_r):
    row = ''
    for c0 in range(0, W, bs_c):
        v = M[r0:r0+bs_r, c0:c0+bs_c].mean()
        row += '#' if v > 0.85 else ('+' if v > 0.6 else ('-' if v > 0.25 else '.'))
    print('%3d  %s' % (r0, row))

# 2) 每列的纵向“字符度”：行内二阶差分能量（横条→低，字符→高）
d2 = np.abs(np.diff(M, axis=1, n=6))
colstruct = d2.mean(axis=0)
print('\n=== column structure energy (per 10 cols) ===')
for c0 in range(0, W, 10):
    v = colstruct[c0:c0+10].mean()
    print('%3d  %.5f  %s' % (c0, v, '#' * int(v*4000)))

# 3) 只看 cols 240..733 里，是否有行的横向变化异常（非纯横条）
sub = M[:, 240:733]
rowstd = sub.std(axis=1)
print('\n=== rows with high horizontal variation in cols 240..733 ===')
thr = np.percentile(rowstd, 97)
print('p50 %.4f p90 %.4f p97 %.4f max %.4f' % (np.percentile(rowstd,50), np.percentile(rowstd,90), thr, rowstd.max()))
for r in range(R):
    if rowstd[r] > thr:
        print('  row %3d std %.4f' % (r, rowstd[r]))
