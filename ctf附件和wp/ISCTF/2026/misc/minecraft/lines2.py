import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

# 补正宽高比：字符约 23 列 x 43 行 → 期望 1.4:1 → 横向再拉 1.33
for tag, r0, r1, fx, fy in [('L1w', 57, 96, 8.0, 6.0),
                            ('L2w', 99, 141, 8.0, 6.0),
                            ('L3w', 143, 182, 8.0, 6.0),
                            ('L2x', 99, 141, 11.0, 6.0)]:
    sub = g[r0:r1, 0:260]
    im = Image.fromarray((sub*255).astype(np.uint8))
    im = im.resize((int(260*fx), int((r1-r0)*fy)), Image.LANCZOS)
    im = im.point(lambda v: 255 if v > 128 else 0)
    im.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\%s.png' % tag)
    print('saved %s %dx%d' % (tag, im.width, im.height))

# 逐字符切分：统计列投影的空白段，估字符框
sub = (g[99:141, 0:260] > 0.6)
col = sub.mean(axis=0)
gaps = []
run = 0
for c in range(len(col)):
    if col[c] < 0.02:
        run += 1
    else:
        if run: gaps.append((c-run, c-1, run))
        run = 0
print('\nblank col runs in L2:', [(a, b) for a, b, n in gaps if n >= 2])
