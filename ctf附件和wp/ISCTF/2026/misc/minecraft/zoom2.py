import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')  # 248 x 1000, 1 col = 1 ms
print('shape', img.shape)

g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

def save(sub, name, fx, fy):
    im = Image.fromarray((sub*255).astype(np.uint8))
    im = im.resize((int(sub.shape[1]*fx), int(sub.shape[0]*fy)), Image.LANCZOS)
    p = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\%s.png' % name
    im.save(p); print('saved %s %dx%d' % (name, im.width, im.height))

save(g, 'full_x3', 1.2, 3.0)
save(g[52:190, 0:250], 'copyA', 5.0, 5.0)
save(g[52:190, 700:950], 'copyB', 5.0, 5.0)

A = g[52:190, 10:225]
B = g[52:190, 744:959]
print('A', A.shape, 'B', B.shape)
d = np.abs(A - B)
print('mean abs diff %.4f  max %.3f  frac>0.3 %.4f' % (d.mean(), d.max(), (d > 0.3).mean()))
save(d, 'diffAB', 5.0, 5.0)
