import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
print('img', img.shape)

# 行内归一化增强
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99.5)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

bw = (g > 0.62).astype(np.uint8)*255
# 文字区：rows 50-195, cols 0-260
crop = bw[50:195, 0:260]
base = Image.fromarray(crop)
print('crop %dx%d' % (base.width, base.height))

# 多种宽高比
for fx, fy, tag in ((1.0, 4.0, 'a'), (0.7, 4.0, 'b'), (0.55, 4.0, 'c'),
                    (1.0, 6.0, 'd'), (0.75, 6.0, 'e')):
    w = int(base.width*fx); h = int(base.height*fy)
    im = base.resize((w, h), Image.LANCZOS)
    im.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\txt_%s.png' % tag)
    print('txt_%s.png %dx%d  (fx=%.2f fy=%.0f)' % (tag, w, h, fx, fy))

# 也做灰度版
crop2 = (g[50:195, 0:260]*255).astype(np.uint8)
Image.fromarray(crop2).resize((260, 580), Image.LANCZOS).save(
    r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\txt_gray.png')
print('txt_gray.png 260x580')
