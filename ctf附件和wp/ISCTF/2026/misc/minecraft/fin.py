import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99.5)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

# 文字区：行 58-182，列 0-245
sub = g[58:182, 0:245]
im = Image.fromarray((sub*255).astype(np.uint8))
# 横向压缩到接近等宽字体比例：字符高约 22 行，宽约 14 列 → 视觉上需要横向缩小
im = im.resize((int(245*0.62), 124*3), Image.LANCZOS)
im = im.point(lambda v: 255 if v > 150 else 0)
im.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\PART3_final.png')
print('saved PART3_final.png', im.size)
