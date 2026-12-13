import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

# 灰带内部（cols 240..734, rows 55..190）：gray≈0.5, white≈1.0
print('=== gray band rows 55..190, cols 240..734 (0.5=gray char " ", 1.0=white char "#") ===')
for r in range(55, 191):
    seg = g[r, 240:734]
    line = ''.join('#' if v > 0.75 else '.' for v in seg)
    print('%3d %s' % (r, line[::2]))
