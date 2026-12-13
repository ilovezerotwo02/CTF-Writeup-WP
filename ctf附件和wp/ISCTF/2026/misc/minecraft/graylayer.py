import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

W = 734
# 灰层：0.42..0.75，单独渲染 cols 200..734
m = (g[:, :W] >= 0.42) & (g[:, :W] < 0.75)
print('gray layer total', m.sum())
rows = m.sum(axis=1)
nz = np.nonzero(rows > 30)[0]
print('rows with gray>30:', len(nz), 'range', (int(nz.min()), int(nz.max())) if len(nz) else None)
print()
for r in range(0, 248, 2):
    seg = m[r, 180:734]
    line = ''.join('#' if v else '.' for v in seg)
    if line.count('#') < 3:
        continue
    print('%3d %s' % (r, line))
