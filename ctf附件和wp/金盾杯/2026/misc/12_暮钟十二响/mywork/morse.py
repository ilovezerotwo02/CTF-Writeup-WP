import wave, numpy as np

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
SR = 8000

# C region: 18000 - 25600 ms  (699 Hz)
lo, hi = int(17.9 * SR), int(25.7 * SR)
seg = a[lo:hi]
hop = 20   # 2.5ms resolution
env = np.sqrt(np.convolve(seg * seg, np.ones(hop) / hop, 'same'))
thr = env.max() * 0.35
on = env > thr

# run-length encode
runs = []
cur = on[0]; n = 1
for v in on[1:]:
    if v == cur:
        n += 1
    else:
        runs.append((cur, n)); cur = v; n = 1
runs.append((cur, n))

print("total runs:", len(runs))
lens = [n for _, n in runs]
print("on-lengths (ms):", sorted({round(n / SR * 1000, 1) for v, n in runs if v}))
print("off-lengths(ms):", sorted({round(n / SR * 1000, 1) for v, n in runs if not v}))

print("\n=== raw sequence (on/off, ms) ===")
for v, n in runs:
    print("%s %6.1f" % ("ON " if v else "off", n / SR * 1000))
