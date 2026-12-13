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
W = 733; OV = C - 734
M = np.zeros((R, W))
M[:, :OV] = 0.5*(g[:, :OV] + g[:, 734:734+OV])
M[:, OV:W] = g[:, OV:W]

def glyph(r0, r1, c0, c1, thr=0.5):
    sub = M[r0:r1, c0:c1] > thr
    rs = np.where(sub.any(axis=1))[0]; cs = np.where(sub.any(axis=0))[0]
    return sub[rs[0]:rs[-1]+1, cs[0]:cs[-1]+1]

def analyze(tag, sub):
    h, w = sub.shape
    rows = sub.sum(axis=1)
    top_w = rows[:3].max()
    bot_w = rows[-3:].max()
    # 顶横杠相对竖笔的左右伸展
    k = int(np.argmax(rows[:5]))
    bar = sub[k]
    bi = np.where(bar)[0]
    # 竖笔：取行 h//2 附近最窄的连续段
    mid_rows = sub[h//3:2*h//3]
    widths = []
    for row in mid_rows:
        ii = np.where(row)[0]
        widths.append((len(ii), ii.mean() if len(ii) else np.nan))
    widths = [x for x in widths if x[0] > 0]
    if not widths:
        print('%-10s empty' % tag); return
    narrow = min(wd for wd, _ in widths)
    # 竖笔中心（用最窄行）
    row_i = None
    for i, row in enumerate(mid_rows):
        ii = np.where(row)[0]
        if len(ii) == narrow:
            row_i = ii; break
    stem_c = row_i.mean() if row_i is not None else np.nan
    print('%-10s w=%2d h=%2d topW=%2d botW=%2d stemW=%d stemC=%.1f  bar[left=%+.1f right=%+.1f]  topFrac=%.2f botFrac=%.2f'
          % (tag, w, h, top_w, bot_w, narrow, stem_c,
             bi.min()-stem_c, bi.max()-stem_c, top_w/w, bot_w/w))

# 建立参照：L2 的 T、h、C、a，以及 L1 的数字 3
analyze('T(The)', glyph(99, 140, 36, 58))
analyze('h(The)', glyph(99, 140, 57, 80))
analyze('e(The)', glyph(99, 140, 80, 100))
analyze('C',      glyph(99, 140, 118, 143))
analyze('h2',     glyph(99, 140, 143, 167))
analyze('a',      glyph(99, 140, 167, 183))
analyze('lA',     glyph(99, 140, 183, 199))
analyze('lB',     glyph(99, 140, 197, 214))
analyze('3(digit)', glyph(56, 98, 106, 138))

# 40x 放大这三个关键字形
def tile(r0, r1, c0, c1, k, name):
    A = glyph(r0, r1, c0, c1)
    b = (np.clip((A-0.15)/0.7, 0, 1)*255).astype(np.uint8)
    Image.fromarray(b).resize((b.shape[1]*k, b.shape[0]*k), Image.NEAREST).save(P + '\\%s.png' % name)
    print('saved %s.png %dx%d x%d' % (name, b.shape[1], b.shape[0], k))

tile(99, 140, 183, 199, 40, 'g_lA')
tile(99, 140, 197, 214, 40, 'g_lB')
tile(99, 140, 143, 167, 40, 'g_h2')
