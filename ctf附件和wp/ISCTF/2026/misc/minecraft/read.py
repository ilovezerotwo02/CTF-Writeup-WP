import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')  # (248,1000) 以 1000ms=1000col
# 用 733 列版本重建（文本在 0-240 列）
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99.5)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

bw = (g > 0.60)
rowf = bw.mean(axis=1)
print('row ink profile:')
for r in range(0, 248, 2):
    v = rowf[r:r+2].mean()
    if v > 0.002:
        print('  row %3d  %.4f  %s' % (r, v, '#'*int(v*300)))

# 全文本区大图：rows 55-200, cols 0-250
crop = (bw[55:200, 0:250]*255).astype(np.uint8)
Image.fromarray(crop).resize((250*5, 145*5), Image.LANCZOS).save(
    r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\textzoom.png')
print('\nsaved textzoom.png 1250x725')

# 逐行打印文本区 ASCII 预览（每 3 行取样，每列采样 1：1）
print('\nASCII preview (rows 55-200, cols 20-240, step 3 rows / 1 col, # = ink):')
for r in range(55, 200, 3):
    line = ''.join('#' if bw[r, c] else '.' for c in range(20, 240))
    print('%3d %s' % (r, line))
