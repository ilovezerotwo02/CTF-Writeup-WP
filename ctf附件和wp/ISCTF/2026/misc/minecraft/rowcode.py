import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
img = np.load(P + r'\faximg.npy')          # 248 x 1000, 0..1
R, C = img.shape

def row_stats(a, b):
    """cols [a,b) 每行的均值/中位/白占比"""
    sub = img[:, a:b]
    return sub.mean(axis=1), np.median(sub, axis=1), (sub > 0.80).mean(axis=1)

print('=== cols 250-730 per-row stats (first 60 rows) ===')
m, md, wf = row_stats(250, 730)
for r in range(0, 60):
    print('r%3d mean=%.4f med=%.4f white=%.4f' % (r, m[r], md[r], wf[r]))

print('\n=== 背景区（rows 0-59, 184-247）白占比序列 ===')
bg = np.concatenate([wf[0:60], wf[184:248]])
print('bg len=%d  unique levels:' % len(bg))
vals, cnts = np.unique(np.round(bg, 4), return_counts=True)
for v, c in zip(vals, cnts):
    if c >= 2:
        print('  %.4f  x%d' % (v, c))

print('\n=== 每行白占比 -> 二值（阈值 0.5）===')
bits_bg = (bg > 0.5).astype(int)
print('bits:', ''.join(map(str, bits_bg)))
print('ones=%d/%d' % (bits_bg.sum(), len(bits_bg)))
# 按 8 位分组转字节
for name, bits in (('bg', bits_bg),):
    s = ''.join(map(str, bits))
    print('\n%s as bytes (MSB first):' % name)
    out = []
    for i in range(0, len(s) - 7, 8):
        out.append(int(s[i:i+8], 2))
    print(' ', bytes([x for x in out if 32 <= x < 127]))
    print('  hex:', ' '.join('%02x' % x for x in out[:40]))

print('\n=== 全部 248 行的白占比（完整序列）===')
for r in range(R):
    print('r%3d %.4f %s' % (r, wf[r], '#' * int(wf[r] * 60)))
