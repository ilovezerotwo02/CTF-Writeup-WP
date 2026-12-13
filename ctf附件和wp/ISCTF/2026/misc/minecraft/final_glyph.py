import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi'
img = np.load(P + r'\faximg.npy')   # 248x1000
R, C = img.shape
g = np.zeros_like(img)
for r in range(R):
    lo, hi = np.percentile(img[r], 2), np.percentile(img[r], 99)
    g[r] = np.clip((img[r] - lo) / (hi - lo + 1e-9), 0, 1)

# 双副本平均（回卷重叠）
OV = C - 734
M = np.empty((R, 733))
M[:, :OV] = 0.5 * (g[:, :OV] + g[:, 734:734 + OV])
M[:, OV:733] = g[:, OV:733]

def show(tag, r0, r1, c0, c1, thr=0.45):
    print('\n=== %s  rows %d..%d cols %d..%d ===' % (tag, r0, r1, c0, c1))
    hdr = '     ' + ''.join(str(c % 10) for c in range(c0, c1))
    print(hdr)
    for r in range(r0, r1):
        line = ''.join('#' if M[r, c] > thr else ('+' if M[r, c] > 0.22 else '.') for c in range(c0, c1))
        print('r%3d %s' % (r, line))

# 1) L2 末尾两个可疑字形 + 前面的 h / a 做参照
show('L2 tail: h a l? l?', 99, 142, 142, 214)

# 2) L3 开头 e n g e _ 与 O n _
show('L3 head/On: e n g e _ O? n _', 143, 186, 122, 186)

# 3) 参照：L1 的 P a r t 3 :
show('L1: P a r t 3 :', 57, 100, 8, 140)

# 4) O 字形内部是否有斜杠（0 的特征）
print('\n=== O? 字形内部墨量（若为带斜杠的 0，中段会有连续墨迹）===')
sub = M[143:182, 118:152]
for r in range(sub.shape[0]):
    row = sub[r]
    ink = ''.join('#' if v > 0.45 else '.' for v in row)
    print('  r%3d %s' % (143 + r, ink))
