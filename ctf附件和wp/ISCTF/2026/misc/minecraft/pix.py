import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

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

def show(tag, r0, r1, c0, c1):
    print('\n=== %s rows %d..%d cols %d..%d ===' % (tag, r0, r1-1, c0, c1-1))
    hdr = '     ' + ''.join(str((c//10) % 10) for c in range(c0, c1))
    hdr2 = '     ' + ''.join(str(c % 10) for c in range(c0, c1))
    print(hdr); print(hdr2)
    for r in range(r0, r1):
        line = ''
        for c in range(c0, c1):
            v = M[r, c]
            line += '#' if v > 0.75 else ('+' if v > 0.55 else ('-' if v > 0.35 else '.'))
        print('%3d  %s' % (r, line))

# L2 末尾两个高字形（l / l ?）
show('L2 tail ll', 98, 145, 160, 215)
# L3 的 O/0
show('L3 O', 143, 188, 118, 148)
# L3 的 n
show('L3 n', 143, 188, 146, 172)
# L1 的数字 3（做字体参照）
show('L1 digit3', 56, 100, 100, 140)
