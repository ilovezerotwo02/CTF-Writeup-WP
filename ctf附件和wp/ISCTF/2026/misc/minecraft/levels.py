import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')  # rows x 1000 cols, fi in Hz
print('shape', img.shape)

# 4 级：把每行前后 734 列两份副本拼起来（用 col 0..733）
H = img.shape[0]
W = 734
page = img[:, :W]

# 各行的动态范围
for name, lo, hi in [('all', 1500, 2350)]:
    pass

# 用全局固定阈值分层（Hz）
levels = [(0, 1300, 'sync  '), (1300, 1630, 'BLACK '), (1630, 1815, 'DARK  '),
          (1815, 2065, 'GRAY  '), (2065, 4000, 'WHITE ')]
for lo, hi, name in levels:
    m = ((page >= lo) & (page < hi))
    rows = m.sum(axis=1)
    nz = np.nonzero(rows > 10)[0]
    print('%-7s total=%7d  rows_with_content=%3d  range=%s' % (
        name, m.sum(), len(nz), (nz.min(), nz.max()) if len(nz) else None))

print()
# 每层单独渲染成 ASCII（只渲染有内容的行，纵向每 2 行取 1）
for lo, hi, name in levels[1:]:
    m = ((page >= lo) & (page < hi)).astype(int)
    rows = m.sum(axis=1)
    nz = np.nonzero(rows > 10)[0]
    if not len(nz):
        continue
    print('===== %s  rows %d..%d =====' % (name, nz.min(), nz.max()))
    r0, r1 = nz.min(), nz.max()
    for r in range(r0, min(r1+1, r0+120)):
        line = ''.join('#' if v else '.' for v in m[r, :240])
        if line.count('#') == 0:
            continue
        print('%3d %s' % (r, line))
    print()
