import sys, numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
lvl = np.load(P + r'\lvl.npy')   # 248 x 1000, 0=black 1=gray 2=white
R, C = lvl.shape
print('lvl', lvl.shape, 'uniq', np.unique(lvl, return_counts=True))

# 双副本回卷平均（用灰度代替）
g = lvl.astype(np.float32) / 2.0
OV = C - 734
M = np.empty((R, 733), dtype=np.float32)
M[:, :OV] = 0.5 * (g[:, :OV] + g[:, 734:734 + OV])
M[:, OV:733] = g[:, OV:733]
print('M', M.shape, 'mean %.3f' % M.mean())

# 每行做 3 级量化后再看
Q = np.round(M * 2) / 2.0

def render(name, r0, r1, c0, c1, scale=10):
    sub = Q[r0:r1, c0:c1]
    # 反色：黑字白底
    im = Image.fromarray((np.clip(1 - sub, 0, 1) * 255).astype(np.uint8))
    im = im.resize(((c1 - c0) * scale, (r1 - r0) * scale), Image.NEAREST)
    out = P + '\\' + name
    im.save(out)
    print(out, im.size)

render('lvl_all.png', 55, 190, 0, 245, 8)

# ASCII 打印三带（三值：'#'=白  '+'=灰  '.'=黑）
for tag, r0, r1 in [('L1', 55, 100), ('L2', 98, 142), ('L3', 140, 188)]:
    print('\n=== %s rows %d..%d (0..245) ===' % (tag, r0, r1))
    for r in range(r0, r1):
        line = ''
        for c in range(0, 245):
            v = Q[r, c]
            line += '#' if v > 0.7 else ('+' if v > 0.3 else '.')
        print('r%3d %s' % (r, line))
