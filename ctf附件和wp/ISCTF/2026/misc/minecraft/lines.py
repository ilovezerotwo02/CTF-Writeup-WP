import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')  # 248 x 1000
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

lines = [('L1', 57, 96), ('L2', 99, 141), ('L3', 143, 182)]
for tag, r0, r1 in lines:
    sub = g[r0:r1, 0:260]
    im = Image.fromarray((sub*255).astype(np.uint8))
    im = im.resize((260*6, (r1-r0)*8), Image.LANCZOS)
    im = im.point(lambda v: 255 if v > 140 else 0)
    p = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\line_%s.png' % tag
    im.save(p)
    print('saved line_%s.png %dx%d  rows %d-%d' % (tag, im.width, im.height, r0, r1))

# 同时确认文字区以外（col 260-1000）是什么
for tag, r0, r1 in [('R1', 57, 96), ('R2', 99, 141), ('R3', 143, 182)]:
    seg = g[r0:r1, 260:1000]
    print('%s cols260-1000: mean %.3f std %.3f min %.3f max %.3f'
          % (tag, seg.mean(), seg.std(), seg.min(), seg.max()))
