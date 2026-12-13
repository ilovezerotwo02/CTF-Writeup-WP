import wave, numpy as np, os

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
n = w.getnframes()
a = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float64)
a /= 32768.0
print("samples", len(a), "dur", len(a) / 8000.0)

# global envelope, 5ms hop
hop = 40
env = np.sqrt(np.convolve(a * a, np.ones(hop) / hop, 'same'))
thr = 0.02
act = env > thr
# find runs
idx = np.where(act)[0]
runs = []
if len(idx):
    s = idx[0]; p = idx[0]
    for i in idx[1:]:
        if i - p > 200:      # 25ms gap tolerance
            runs.append((s, p)); s = i
        p = i
    runs.append((s, p))
print("activity runs:", len(runs))
for r in runs[:80]:
    print("  %7.1f - %7.1f ms   len %6.1f" % (r[0] / 8.0, r[1] / 8.0, (r[1] - r[0]) / 8.0))
