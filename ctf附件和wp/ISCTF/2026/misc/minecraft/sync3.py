import sys, numpy as np, wave
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav'
w = wave.open(P, 'rb')
sr = w.getframerate(); n = w.getnframes()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
w.close()
print('sr', sr, 'n', n, 'dur', n / sr)

N = len(a)
X = np.fft.rfft(a)
fq = np.fft.rfftfreq(N, 1.0 / sr)
mask = (fq >= 1150) & (fq <= 1265)
Y = np.zeros_like(X); Y[mask] = X[mask]
band = np.fft.irfft(Y, N)
hop = int(0.001 * sr)
m = N // hop
env = np.array([np.sqrt(np.mean(band[i*hop:(i+1)*hop]**2)) for i in range(m)])
print('env frames', m, 'max %.1f mean %.1f p98 %.1f' % (env.max(), env.mean(), np.percentile(env, 98)))
th = np.percentile(env, 98)
on = env > th
# find pulses
pulses = []
i = 0
while i < m:
    if on[i]:
        j = i
        while j < m and on[j]:
            j += 1
        pulses.append((i, j - i))
        i = j
    else:
        i += 1
# merge close
merged = []
for s, l in pulses:
    if merged and s - (merged[-1][0] + merged[-1][1]) < 300:
        merged[-1] = (merged[-1][0], s + l - merged[-1][0])
    else:
        merged.append((s, l))
print('pulses', len(pulses), 'merged', len(merged))
st = np.array([x[0] for x in merged])
iv = np.diff(st)
print('interval: min %d max %d median %.1f' % (iv.min(), iv.max(), np.median(iv)))
h = {}
for v in iv:
    b = int(round(v / 10.0)) * 10
    h[b] = h.get(b, 0) + 1
for k in sorted(h):
    print('  %5d ms : %d' % (k, h[k]))
print('\nfirst 40 starts:', list(st[:40]))
print('\nintervals < 700:', [(int(st[i]), int(iv[i])) for i in range(len(iv)) if iv[i] < 700][:60])
print('\nlast 20 starts:', list(st[-20:]))
