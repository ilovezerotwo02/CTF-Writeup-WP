import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

# 在灰底区 (cols 245..734) 里找白色文字
sub = g[:, 245:734]
print('gray band stats: mean %.3f std %.3f' % (sub.mean(), sub.std()))

# 每行在灰带内的白像素占比
for r in range(0, 248):
    row = sub[r]
    w = (row > 0.80).sum()
    if w > 5:
        print('row %3d white=%3d  mean=%.3f' % (r, w, row.mean()))
