import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

A = g[55:185, 5:230]; B = g[55:185, 5+734:230+734]
M = 0.5*(A+B)

def art(x0, x1, y0, y1, label):
    print('=== %s  x[%d,%d) y[%d,%d) ===' % (label, x0, x1, y0, y1))
    for r in range(y0, y1):
        row = M[r-55, x0-5:x1-5]
        print('%3d %s' % (r, ''.join('#' if v > 0.55 else ('+' if v > 0.30 else '.') for v in row)))
    print()

# L2 尾部: "Chall" 的 a + l + l
art(155, 215, 99, 142, 'L2 tail (Chall)')
# L3: "_On_" 区域
art(115, 190, 143, 183, 'L3 (_On_)')
# 参考: L1 的 t 与 3
art(100, 140, 57, 97, 'L1 (t 3:)')
