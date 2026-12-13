import sys, numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
img = np.load(P + r'\faximg.npy')
R, C = img.shape
g = np.zeros_like(img)
for r in range(R):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r] - lo) / (hi - lo + 1e-9), 0, 1)

OV = C - 734
M = np.empty((R, 733))
M[:, :OV] = 0.5 * (g[:, :OV] + g[:, 734:734 + OV])
M[:, OV:733] = g[:, OV:733]

# 三条文本带，独立渲染，超大放大
bands = [('L1', 55, 100), ('L2', 98, 142), ('L3', 140, 186)]
for name, r0, r1 in bands:
    sub = M[r0:r1, 0:240]
    im = Image.fromarray((np.clip(sub, 0, 1) * 255).astype(np.uint8))
    im = im.resize((240 * 10, (r1 - r0) * 10), Image.NEAREST)
    out = P + '\\big_%s.png' % name
    im.save(out)
    print(out, im.size)

# 全三条叠加一张，白底黑字
big = M[55:186, 0:240]
im = Image.fromarray((np.clip(1.0 - big, 0, 1) * 255).astype(np.uint8))
im = im.resize((240 * 8, 131 * 8), Image.LANCZOS)
im.save(P + '\\big_all.png')
print(P + '\\big_all.png', im.size)
