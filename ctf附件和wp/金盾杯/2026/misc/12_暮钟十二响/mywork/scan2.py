import wave, numpy as np

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
SR = 8000

hop = 40
env = np.sqrt(np.convolve(a * a, np.ones(hop) / hop, 'same'))
act = env > 0.02
idx = np.where(act)[0]
runs = []
s = idx[0]; p = idx[0]
for i in idx[1:]:
    if i - p > 200:
        runs.append((s, p)); s = i
    p = i
runs.append((s, p))

print("=== all %d runs ===" % len(runs))
prev_end = None
for k, (s, e) in enumerate(runs):
    gap = "" if prev_end is None else "  gap %7.1f" % ((s - prev_end) / 8.0)
    print("%3d  %8.1f - %8.1f  len %7.1f%s" % (k, s / 8.0, e / 8.0, (e - s) / 8.0, gap))
    prev_end = e
