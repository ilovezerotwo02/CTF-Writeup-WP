import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
img = np.load(P + r'\faximg.npy')
R, C = img.shape
g = np.zeros_like(img)
for r in range(R):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r] - lo) / (hi - lo + 1e-9), 0, 1)

print('=== cols 250..730 的行内统计（找反色暗字）===')
sub = g[:, 250:730]
print('global mean=%.4f std=%.4f min=%.4f max=%.4f' % (sub.mean(), sub.std(), sub.min(), sub.max()))
# 每行：最小值、Q10、Q90、对比度
rows = []
for r in range(R):
    v = sub[r]
    rows.append((r, v.min(), np.percentile(v, 10), np.median(v), np.percentile(v, 90), v.max()))
print('rows with (max-min) > 0.25:')
for t in rows:
    if t[5] - t[1] > 0.25:
        print('  r%3d min=%.3f p10=%.3f med=%.3f p90=%.3f max=%.3f' % t)

print('\n=== cols 250..730 逐行渲染 (阈值取该行中位数-0.12) ===')
for r in range(0, R, 1):
    v = sub[r]
    m = np.median(v)
    line = ''.join('#' if x < m - 0.12 else ('+' if x < m - 0.05 else '.') for x in v[::4])
    if line.strip('.'):
        print('r%3d %s' % (r, line))

print('\n=== rows 184..247, cols 0..250 渲染 ===')
for r in range(184, R):
    line = ''.join('#' if g[r, c] > 0.45 else ('+' if g[r, c] > 0.25 else '.') for c in range(0, 250))
    if line.strip('.'):
        print('r%3d %s' % (r, line))
print('(no output above = 空白)')
