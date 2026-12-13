import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

p = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\ng733.png'
im = Image.open(p).convert('L')
a = np.array(im).astype(np.float64)/255.0
print('ng733', a.shape, 'min %.2f max %.2f mean %.3f' % (a.min(), a.max(), a.mean()))

# 行方向墨量：偏离中位灰度的程度
med = np.median(a)
dev = np.abs(a - med).mean(axis=1)
print('\nrow deviation profile (rows 50-200):')
for r in range(50, 200):
    if dev[r] > 0.02:
        print('  row %3d  dev %.3f  %s' % (r, dev[r], '#'*int(dev[r]*200)))

bands = [('A', 55, 98), ('B', 99, 143), ('C', 144, 190)]
for tag, r0, r1 in bands:
    sub = a[r0:r1, 0:255]
    lo, hi = sub.min(), sub.max()
    n = ((sub-lo)/max(hi-lo, 1e-6)*255).astype(np.uint8)
    img = Image.fromarray(n).resize((255*8, (r1-r0)*8), Image.NEAREST)
    out = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\band_%s.png' % tag
    img.save(out)
    print('saved band_%s.png %dx%d (rows %d-%d)' % (tag, img.width, img.height, r0, r1))
