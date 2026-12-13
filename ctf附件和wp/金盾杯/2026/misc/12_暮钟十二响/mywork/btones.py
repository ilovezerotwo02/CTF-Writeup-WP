import wave, numpy as np

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
SR = 8000

lo, hi = int(8.9 * SR), int(16.4 * SR)
seg = a[lo:hi]

# band energies for the three tones
def band(x, f0, bw=60):
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    m = np.abs(np.fft.rfft(x))
    return m[(f > f0 - bw) & (f < f0 + bw)].max()

# frame-by-frame (5ms hop)
hop = 40
nfr = len(seg) // hop
frames = []
for i in range(nfr):
    x = seg[i * hop:(i + 1) * hop]
    if len(x) < 16:
        break
    frames.append((band(x, 1200), band(x, 1440), band(x, 1680)))

F = np.array(frames)
print("frames:", len(F))
mx = F.max()
print("max band energies:", mx)

# binary per frame per tone
B = (F > mx * 0.25).astype(int)
# find rows that have any activity
act = B.any(axis=1)
idx = np.where(act)[0]
runs = []
s = idx[0]; p = idx[0]
for i in idx[1:]:
    if i - p > 2:
        runs.append((s, p)); s = i
    p = i
runs.append((s, p))

print("\nactive runs (frames of 5ms), count=%d" % len(runs))
for k, (s, e) in enumerate(runs):
    pat = "".join("".join(str(v) for v in B[j]) for j in range(s, e + 1))
    # summarize: dominant pattern per 5ms frame
    sub = ["%d%d%d" % tuple(B[j]) for j in range(s, e + 1)]
    print("%3d  %7.1f-%7.1f ms  len=%d  %s" % (k, s * 5, (e + 1) * 5, e - s + 1, " ".join(sub)))
