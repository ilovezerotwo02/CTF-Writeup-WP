import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')
g = np.zeros_like(img)
for r in range(img.shape[0]):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r]-lo)/(hi-lo), 0, 1) if hi-lo > 1e-6 else 0

bw = g > 0.6

def segs(r0, r1, c0=0, c1=260, minw=2):
    col = bw[r0:r1, c0:c1].mean(axis=0)
    out = []
    s = None
    for i, v in enumerate(col):
        if v >= 0.03:
            if s is None: s = i
        else:
            if s is not None and i-s >= minw:
                out.append((s+c0, i-1+c0))
            s = None
    if s is not None: out.append((s+c0, c1-1+c0))
    return out

for tag, r0, r1 in [('L1', 57, 96), ('L2', 99, 141), ('L3', 143, 182)]:
    ss = segs(r0, r1)
    print('%s rows %d-%d -> %d glyph boxes' % (tag, r0, r1, len(ss)))
    print('   ', ss)

# 逐字形导出，横向放大 12x 纵向 6x，白底黑字
boxes = []
for tag, r0, r1 in [('L1', 57, 96), ('L2', 99, 141), ('L3', 143, 182)]:
    for i, (a, b) in enumerate(segs(r0, r1)):
        boxes.append((tag, i, r0, r1, a, b))

# 拼一张大图，每个字形一格
cell_w, cell_h = 260, 240
n = len(boxes)
cols = 8
rows = (n+cols-1)//cols
canvas = Image.new('L', (cols*cell_w, rows*cell_h), 0)
from PIL import ImageDraw
dr = ImageDraw.Draw(canvas)
for k, (tag, i, r0, r1, a, b) in enumerate(boxes):
    sub = (bw[r0:r1, a:b+1]*255).astype(np.uint8)
    im = Image.fromarray(sub)
    w = max(1, b+1-a)
    im = im.resize((min(cell_w-20, w*10), cell_h-40), Image.LANCZOS)
    cx = (k % cols)*cell_w + 10
    cy = (k//cols)*cell_h + 10
    canvas.paste(im, (cx, cy))
    dr.text((cx+2, cy+cell_h-30), '%s%d c%d-%d' % (tag, i, a, b), fill=255)

canvas.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\glyphs.png')
print('\nsaved glyphs.png %dx%d, %d glyphs' % (canvas.width, canvas.height, n))
