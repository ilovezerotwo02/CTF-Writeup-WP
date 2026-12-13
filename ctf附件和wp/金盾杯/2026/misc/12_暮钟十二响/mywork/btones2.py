import wave, numpy as np

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
SR = 8000

lo, hi = int(8.9 * SR), int(16.4 * SR)
seg = a[lo:hi]
N = len(seg)

def goertzel(x, f):
    n = np.arange(len(x))
    w = 2 * np.pi * f / SR
    c = np.cos(w); s = np.sin(w)
    re = np.sum(x * c); im = np.sum(x * s)
    return np.hypot(re, im) / len(x)

FREQ = (1200.0, 1440.0, 1680.0)
hop = 40            # 5ms
win = 320           # 40ms window
nf = (N - win) // hop
E = np.zeros((nf, 3))
for i in range(nf):
    x = seg[i * hop:i * hop + win] * np.hanning(win)
    for k, f in enumerate(FREQ):
        E[i, k] = goertzel(x, f)

mx = E.max()
B = (E > mx * 0.22).astype(int)
act = B.any(axis=1)
idx = np.where(act)[0]
runs = []
s = idx[0]; p = idx[0]
for i in idx[1:]:
    if i - p > 3:
        runs.append((s, p)); s = i
    p = i
runs.append((s, p))

print("runs:", len(runs))
for k, (s, e) in enumerate(runs):
    sub = ["%d%d%d" % tuple(B[j]) for j in range(s, e + 1)]
    print("%3d  %7.1f-%7.1f ms  n=%2d  %s" % (k, s * 5, (e + 1) * 5, e - s + 1, " ".join(sub)))
