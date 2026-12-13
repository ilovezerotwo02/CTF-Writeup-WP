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

def bbox(r0, r1, c0, c1, thr=0.55):
    sub = M[r0:r1, c0:c1] > thr
    rs = np.where(sub.any(axis=1))[0]
    cs = np.where(sub.any(axis=0))[0]
    if len(rs) == 0: return None
    return (r0+rs[0], r0+rs[-1], c0+cs[0], c0+cs[-1])

def strokes(r0, r1, c0, c1, thr=0.55):
    """返回：顶横杠宽、底横杠宽、竖笔最窄处宽、竖笔中心相对字符框的偏移"""
    sub = M[r0:r1, c0:c1] > thr
    h, w = sub.shape
    rowsum = sub.sum(axis=1)
    # 顶部连续有墨行
    top_rows = [i for i in range(h) if rowsum[i] > w*0.45]
    bot_rows = [i for i in range(h-1, -1, -1) if rowsum[i] > w*0.45]
    topw = max((rowsum[i] for i in range(min(6, h))), default=0)
    botw = max((rowsum[i] for i in range(max(0, h-6), h)), default=0)
    # 中间段最窄宽度 + 位置
    mid = sub[h//3:2*h//3]
    if mid.size:
        ws = mid.sum(axis=1)
        narrow = ws.min()
        # 找最窄行的墨迹中心
        k = int(np.argmin(ws))
        cols = np.where(mid[k])[0]
        center_off = (cols.mean() + w/2 - w/2) / w if len(cols) else 0
        center = cols.mean()/w if len(cols) else 0
    else:
        narrow, center = 0, 0
    return dict(w=w, h=h, topw=int(topw), botw=int(botw), narrow=int(narrow),
                center=round(float(center), 3),
                top_frac=round(topw/w, 2), bot_frac=round(botw/w, 2),
                narrow_frac=round(narrow/w, 2))

targets = {
    'L1 "3"  (digit)':      (58, 96, 107, 137),
    'L2 "C"  (letter)':     (99, 136, 119, 143),
    'L2 "h"  (letter l-h)': (99, 136, 140, 166),
    'L2 last "l?"':         (99, 136, 196, 213),
    'L2 2nd-last "l?"':     (99, 136, 183, 200),
    'L3 "O?"':              (141, 178, 116, 150),
    'L3 "n"':               (141, 178, 150, 176),
    'L3 "e" (first)':       (141, 178, 14, 40),
}
print('%-22s %s' % ('glyph', 'w  h  top  bot  narrow  center  top%%  bot%%  nar%%'))
for k, (r0, r1, c0, c1) in targets.items():
    b = bbox(r0, r1, c0, c1)
    if not b: 
        print('%-22s EMPTY' % k); continue
    s = strokes(b[0], b[1]+1, b[2], b[3]+1)
    print('%-22s %2d %2d  %2d   %2d    %2d    %.2f   %.2f  %.2f  %.2f'
          % (k, s['w'], s['h'], s['topw'], s['botw'], s['narrow'],
             s['center'], s['top_frac'], s['bot_frac'], s['narrow_frac']))

# 生成两个字形的高清对比图（左：L2 倒数第二，右：L2 最后一个）
def tile(r0, r1, c0, c1):
    A = M[r0:r1, c0:c1]
    return (np.clip((A-0.15)/0.7, 0, 1)*255).astype(np.uint8)
a = tile(99, 136, 183, 200)
b = tile(99, 136, 196, 213)
c = tile(141, 178, 116, 150)
canvas = np.zeros((40, 17+13+34, ), dtype=np.uint8)
big = np.zeros((40, 70), dtype=np.uint8)
big[:a.shape[0], :a.shape[1]] = a
big[:b.shape[0], a.shape[1]:a.shape[1]+b.shape[1]] = b
big[:c.shape[0], a.shape[1]+b.shape[1]:a.shape[1]+b.shape[1]+c.shape[1]] = c
Image.fromarray(big).resize((70*16, 40*16), Image.NEAREST).save(P + r'\cmp_ll_O.png')
print('\nsaved cmp_ll_O.png  (left=l?, mid=l?, right=O?)')
