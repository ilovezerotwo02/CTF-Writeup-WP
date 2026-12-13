import sys, numpy as np, wave
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav'
w = wave.open(P, 'rb'); sr = w.getframerate(); n = w.getnframes()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64); w.close()

N = len(a)
X = np.fft.rfft(a); fq = np.fft.rfftfreq(N, 1.0 / sr)

def band_irfft(f0, f1):
    Y = np.zeros_like(X); m = (fq >= f0) & (fq <= f1); Y[m] = X[m]
    return np.fft.irfft(Y, N)

# 1200Hz 同步；1500 黑；1900 灰；2300 白
sync = band_irfft(1150, 1265)
lvl_black = band_irfft(1440, 1560)
lvl_gray  = band_irfft(1830, 1970)
lvl_white = band_irfft(2230, 2370)

hop = int(0.001 * sr); m = N // hop
def env(x):
    return np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) for i in range(m)])
es, eb, eg, ew = env(sync), env(lvl_black), env(lvl_gray), env(lvl_white)
print('sync p98 %.1f | black mean %.1f | gray mean %.1f | white mean %.1f' %
      (np.percentile(es, 98), eb.mean(), eg.mean(), ew.mean()))

th = np.percentile(es, 98); on = es > th
pul = []; i = 0
while i < m:
    if on[i]:
        j = i
        while j < m and on[j]: j += 1
        pul.append((i, j - i)); i = j
    else: i += 1
merged = []
for s, l in pul:
    if merged and s - (merged[-1][0] + merged[-1][1]) < 300:
        merged[-1] = (merged[-1][0], s + l - merged[-1][0])
    else: merged.append((s, l))
st = [x[0] for x in merged]
print('syncs', len(st))

# 建图：每行 1000 列，取三电平的能量最大值作为类别
ROWS = 248
img = np.zeros((ROWS, 1000), dtype=np.float32)
for r in range(ROWS):
    s0 = st[r] + 8
    for c in range(1000):
        k = s0 + c
        if k >= m: break
        vals = (eb[k], eg[k], ew[k])
        img[r, c] = float(np.argmax(vals))  # 0=black 1=gray 2=white
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\lvl.npy', img)

print('\n=== 每行右侧区(cols 300..700) 的类别占比 (0=黑 1=灰 2=白) ===')
seg = img[:, 300:700]
for r in range(0, ROWS):
    row = seg[r]
    f0 = float(np.mean(row == 0)); f1 = float(np.mean(row == 1)); f2 = float(np.mean(row == 2))
    flag = ''
    if f2 > 0.8: flag = 'WHITE'
    elif f1 > 0.8: flag = 'GRAY'
    elif f0 > 0.5: flag = 'BLACK'
    print('r%3d  b=%.2f g=%.2f w=%.2f  %s' % (r, f0, f1, f2, flag))
