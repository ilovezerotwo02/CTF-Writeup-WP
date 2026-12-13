import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
img = np.load(P + r'\faximg.npy')   # 248 x 1000
R, C = img.shape
g = np.zeros_like(img)
for r in range(R):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r] - lo) / (hi - lo + 1e-9), 0, 1)

print('=== L1 完整 ASCII: rows 52..100, cols 0..250 (thr 0.45) ===')
for r in range(52, 101):
    line = ''.join('#' if g[r, c] > 0.45 else ('+' if g[r, c] > 0.25 else '.') for c in range(0, 250))
    print('r%3d %s' % (r, line))

print()
print('=== 暗灰层 0.12..0.48 在 cols 0..250 的像素分布 ===')
mask = (g[:, 0:250] > 0.12) & (g[:, 0:250] < 0.48)
print('total dark-gray px:', int(mask.sum()))
for r in range(R):
    n = int(mask[r].sum())
    if n > 3:
        print('  r%3d n=%3d' % (r, n))
