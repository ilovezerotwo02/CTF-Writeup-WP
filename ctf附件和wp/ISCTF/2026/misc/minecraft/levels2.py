import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
print('shape', img.shape, 'dtype', img.dtype, 'min %.3f max %.3f' % (img.min(), img.max()))

# 每行归一化（去掉逐行电平漂移）——但保留真实分级
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

h, _ = np.histogram(g.ravel(), bins=20, range=(0, 1))
print('\nhistogram (20 bins):')
for i, c in enumerate(h):
    print('  %.2f-%.2f  %8d  %s' % (i/20, (i+1)/20, c, '#'*int(60*c/h.max())))

# 分层渲染（4 级）
W = 734
for lo, hi, name in [(0.0, 0.15, 'L0 sync/black'), (0.15, 0.42, 'L1 dark'),
                     (0.42, 0.72, 'L2 gray'), (0.72, 1.01, 'L3 white')]:
    m = (g[:, :W] >= lo) & (g[:, :W] < hi)
    rows = m.sum(axis=1)
    nz = np.nonzero(rows > 15)[0]
    print('\n===== %s : total %d, rows_with_content %d, range %s =====' % (
        name, m.sum(), len(nz), (int(nz.min()), int(nz.max())) if len(nz) else None))
    if not len(nz):
        continue
    for r in range(int(nz.min()), min(int(nz.max())+1, int(nz.min())+110)):
        line = ''.join('#' if v else '.' for v in m[r, :235])
        if line.count('#') < 2:
            continue
        print('%3d %s' % (r, line))
