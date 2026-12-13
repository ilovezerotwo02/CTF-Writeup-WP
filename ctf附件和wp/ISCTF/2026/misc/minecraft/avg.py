import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')  # 248 x 1000
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

# 两副本平均（第二份在 +734 列）；先求精确偏移
A = g[55:185, 5:230]
best = None
for off in range(720, 750):
    B = g[55:185, 5+off:230+off]
    d = np.abs(A-B).mean()
    if best is None or d < best[0]:
        best = (d, off)
print('best offset %d  mean|A-B| %.4f' % (best[1], best[0]))
off = best[1]

B = g[55:185, 5+off:230+off]
M = 0.5*(A+B)
print('avg: mean %.3f  std %.3f' % (M.mean(), M.std()))

# 打印三行文本的灰度值（0-9 → 灰阶），横向 1 列 1 字符
m = (M*9).astype(int)
print('\ngray map rows 0-129 (each char = 1 col, . = dark, 9 = white):')
for r in range(0, 130, 2):
    line = ''.join(str(v) if v < 5 else ('#' if v > 7 else '=') for v in m[r])
    print('%3d %s' % (55+r, line))

# 高倍渲染（灰度，不阈值）
im = Image.fromarray((M*255).astype(np.uint8))
im = im.resize((225*9, 130*7), Image.LANCZOS)
im.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\avg_text.png')
print('\nsaved avg_text.png %dx%d' % (im.width, im.height))
