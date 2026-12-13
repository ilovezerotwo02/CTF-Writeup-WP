import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
img = np.load(P + r'\faximg.npy')            # 248 x 1000, 0..1
R, C = img.shape

# 逐行归一
g = np.zeros_like(img)
for r in range(R):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

# 同一扫描行的回卷副本：cols 0..266 == cols 733..999
W = 733
OV = C - 734                     # 266：左副本与右副本的重叠列数
M = np.zeros((R, W))
M[:, :OV] = 0.5*(g[:, :OV] + g[:, 734:734+OV])
M[:, OV:W] = g[:, OV:W]
print('M shape', M.shape, 'mean %.4f' % M.mean())

def crop(name, r0, r1, c0, c1, k):
    A = M[r0:r1, c0:c1]
    q = np.clip((A - 0.15)/(0.85-0.15), 0, 1)          # 对比拉伸
    q3 = np.digitize(q, [0.33, 0.66]) * 127            # 3 级量化
    Image.fromarray(q3.astype(np.uint8)).resize(((c1-c0)*k, (r1-r0)*k), Image.NEAREST).save(P + '\\%s.png' % name)
    print('saved %s.png  %dx%d -> x%d' % (name, c1-c0, r1-r0, k))
    return A

def profile(A, r0, tag):
    ink = (A > 0.6).sum(axis=0)
    s = ''
    for v in ink:
        s += ('#' if v >= A.shape[0]*0.35 else ('+' if v >= A.shape[0]*0.12 else ('-' if v > 0 else '.')))
    print('\n%s col profile:' % tag)
    for i in range(0, len(s), 120):
        print('  %3d %s' % (i, s[i:i+120]))
    # 连续有墨段
    runs, st = [], None
    for i, v in enumerate(ink):
        if v > 0 and st is None: st = i
        if v == 0 and st is not None:
            runs.append((st, i-1)); st = None
    if st is not None: runs.append((st, len(ink)-1))
    print('  ink runs:', runs)

A1 = crop('z_L1', 56, 98, 0, 240, 12)
A2 = crop('z_L2', 98, 143, 0, 240, 12)
A3 = crop('z_L3', 143, 188, 0, 240, 12)
profile(A1, 0, 'L1'); profile(A2, 0, 'L2'); profile(A3, 0, 'L3')

# 末两字符精细裁剪（L2 尾部 / L3 的 On）
crop('z_L2tail', 98, 143, 150, 235, 24)
crop('z_L3On', 143, 188, 120, 235, 24)
crop('z_L1num', 56, 98, 100, 175, 24)
