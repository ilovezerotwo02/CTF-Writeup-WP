import sys, numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
lvl = np.load(P + r'\lvl.npy').astype(np.float32) / 2.0   # 248 x 1000

A = lvl[50:190, 0:240]
B = lvl[50:190, 734:974]
print('A', A.shape, 'B', B.shape)

# 逐行相关
rs = []
for i in range(A.shape[0]):
    a = A[i]; b = B[i]
    if a.std() < 1e-6 or b.std() < 1e-6:
        rs.append(1.0 if a.std() < 1e-6 and b.std() < 1e-6 else 0.0)
    else:
        rs.append(float(np.corrcoef(a, b)[0, 1]))
rs = np.array(rs)
print('row corr: mean %.4f min %.4f max %.4f' % (rs.mean(), rs.min(), rs.max()))
bad = np.argsort(rs)[:15]
print('worst rows (abs row index, corr, meanA, meanB):')
for i in bad:
    print('  r%3d  corr %+.4f  meanA %.3f meanB %.3f  diff %.3f'
          % (i + 50, rs[i], A[i].mean(), B[i].mean(), np.abs(A[i] - B[i]).mean()))

# 打印差异最大的 5 行，逐列 ASCII 对比
def row_ascii(v, thr=0.5):
    return ''.join('#' if x > thr else '.' for x in v)

print('\n=== per-row diff detail (cols 0..240) ===')
for i in bad[:6]:
    print('r%d A: %s' % (i + 50, row_ascii(A[i])))
    print('r%d B: %s' % (i + 50, row_ascii(B[i])))
    print()

# 渲染 A 与 B 的 24 倍放大图
def save(v, name):
    im = Image.fromarray((np.clip(1 - v, 0, 1) * 255).astype(np.uint8))
    im = im.resize((v.shape[1] * 10, v.shape[0] * 8), Image.NEAREST)
    im.save(P + '\\' + name); print(name, im.size)

save(A, 'copyA.png'); save(B, 'copyB.png')
