import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
img = np.load(P + r'\faximg.npy')
R, C = img.shape
g = np.zeros_like(img)
for r in range(R):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r] - lo) / (hi - lo + 1e-9), 0, 1)

print('=== 每行 cols 0..250 的均值（找暗带）===')
for r in range(0, R, 1):
    v = g[r, 0:250]
    print('r%3d mean=%.3f min=%.3f max=%.3f' % (r, v.mean(), v.min(), v.max()))
