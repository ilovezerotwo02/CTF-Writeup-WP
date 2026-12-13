import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
img = np.load(P + r'\faximg.npy')
R, C = img.shape
g = np.zeros_like(img)
for r in range(R):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

# 1) 每行墨量（三档阈值），找所有墨带边界
ink = (g[:, :240] > 0.35).sum(axis=1)
print('=== rows with ink>0 in cols 0-240 ===')
runs = []
inr = False
for r in range(R):
    if ink[r] > 0 and not inr:
        s = r; inr = True
    elif ink[r] == 0 and inr:
        runs.append((s, r-1, int(ink[s:r].max()))); inr = False
if inr: runs.append((s, R-1, int(ink[s:].max())))
for s, e, mx in runs:
    print('  rows %3d-%3d  h=%2d  maxink=%3d' % (s, e, e-s+1, mx))

# 2) rows 136-155 逐行逐列，看 145 那条到底是什么
print('\n=== rows 134-158 detail (cols 0-260) ===')
for r in range(134, 159):
    row = g[r, :260]
    cs = np.where(row > 0.35)[0]
    if len(cs):
        # 找连续段
        segs = []
        st = cs[0]; pv = cs[0]
        for c in cs[1:]:
            if c - pv > 3:
                segs.append((st, pv)); st = c
            pv = c
        segs.append((st, pv))
        print('  r%3d n=%3d segs=%s' % (r, len(cs), segs[:8]))
    else:
        print('  r%3d  (empty)' % r)

# 3) cols 240-734 是否存在任何结构（低阈值 0.3，只看文字带 rows 55-185）
print('\n=== cols 240-734 inside text band (thr 0.30) ===')
sub = g[55:186, 240:735]
b = sub > 0.30
print('  total white px=%d  per-row mean=%.1f  rows with >5 px: %d'
      % (b.sum(), b.sum(axis=1).mean(), int((b.sum(axis=1) > 5).sum())))
rs = np.where(b.sum(axis=1) > 5)[0]
if len(rs):
    print('  such rows: %s' % (rs + 55)[:40].tolist())
# 该区的行间差 vs 列间差（结构能量）
dv = float(np.abs(np.diff(sub, axis=0)).mean()); dh = float(np.abs(np.diff(sub, axis=1)).mean())
print('  dv=%.4f dh=%.4f  ratio=%.3f  (row-structure if ratio>dh)' % (dv, dh, dv/dh))

# 4) 第二份副本是否与第一份完全一致（逐行相关）
A = g[55:186, 0:240]; B = g[55:186, 734:974]
Ac = A - A.mean(axis=1, keepdims=True); Bc = B - B.mean(axis=1, keepdims=True)
den = np.sqrt((Ac**2).sum(axis=1) * (Bc**2).sum(axis=1)); den[den == 0] = 1e-9
print('\n=== copy A vs copy B row correlation: mean=%.4f min=%.4f ==='
      % (((Ac*Bc).sum(axis=1)/den).mean(), ((Ac*Bc).sum(axis=1)/den).min()))

# 5) 渲染 rows 130-190 / cols 0-240 的 12x 放大图，专门看 L3 上方
crop = g[130:190, 0:240]
Image.fromarray((np.clip((crop-0.15)/0.7, 0, 1)*255).astype(np.uint8)).resize(
    (240*10, 60*10), Image.NEAREST).save(P + r'\gap_130_190.png')
print('saved gap_130_190.png 2400x600')

# 6) L3 行右侧：最后一个 _ 之后是否还有字符
print('\n=== L3 row cols 150-240 detail ===')
for r in range(150, 182):
    row = g[r, 150:240]
    cs = np.where(row > 0.35)[0]
    if len(cs):
        print('  r%3d cols %s' % (r, (cs+150).tolist()[:20]))
