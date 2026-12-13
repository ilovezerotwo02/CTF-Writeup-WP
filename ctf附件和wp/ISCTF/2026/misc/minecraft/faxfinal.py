import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

# 双副本平均（偏移 734），只取左侧文字块
A = g[52:190, 0:240]
B = g[52:190, 734:974]
M = 0.5*(A+B)

# 二值化 + 放大 6x，保存清晰版本
bw = (M*255).astype(np.uint8)
im = Image.fromarray(bw).resize((240*6, 138*6), Image.NEAREST)
im.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\fax_final.png')
print('saved fax_final.png %dx%d' % (im.width, im.height))

# 同时输出 1:1 二值 ASCII（阈值 0.5）
print('\n=== rows 52..190, cols 0..240 (binarized 0.5) ===')
for r in range(0, 138, 1):
    line = ''.join('#' if v > 0.5 else '.' for v in M[r])
    print('%3d %s' % (52+r, line))
