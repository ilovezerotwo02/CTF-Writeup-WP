import wave, numpy as np

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
SR = 8000

# B region ~9.0s .. 16.2s
lo, hi = int(8.9 * SR), int(16.4 * SR)
seg = a[lo:hi]
env = np.sqrt(np.convolve(seg * seg, np.ones(16) / 16, 'same'))
on = env > env.max() * 0.30

def morph(m, k):
    d = m.copy()
    for i in range(1, k):
        d[i:] |= m[:-i]; d[:-i] |= m[i:]
    e = d.copy()
    for i in range(1, k):
        e[i:] &= d[:-i]; e[:-i] &= d[i:]
    return e

on = morph(on, 10)
runs = []
cur = on[0]; n = 1
for v in on[1:]:
    if v == cur:
        n += 1
    else:
        runs.append((cur, n)); cur = v; n = 1
runs.append((cur, n))
if not runs[0][0]:
    runs = runs[1:]

print("on/off runs:", len(runs))
ons = [n for v, n in runs if v]
print("on ms:", sorted({round(n / SR * 1000) for n in ons}))
offs = [n for v, n in runs if not v]
print("off ms:", sorted({round(n / SR * 1000) for n in offs}))

# group into triplets of ON pulses (5-10-5)
pulses = []
t = 0
for v, n in runs:
    if v:
        pulses.append((t, t + n))
    t += n

print("\npulses:", len(pulses))
# merge pulses separated by < 3ms into one
mg = []
for s, e in pulses:
    if mg and s - mg[-1][1] < 40:      # 5ms
        mg[-1] = (mg[-1][0], e)
    else:
        mg.append((s, e))
print("merged pulses:", len(mg))

groups = [mg[i:i + 3] for i in range(0, len(mg) - len(mg) % 3, 3)]
print("groups:", len(groups))
prev = None
rows = []
for gi, g in enumerate(groups):
    st = g[0][0] / SR * 1000 + lo / SR * 1000
    en = g[-1][1] / SR * 1000 + lo / SR * 1000
    gap = None if prev is None else round(st - prev, 1)
    rows.append((gi, round(st, 1), round(en, 1), gap))
    prev = en

for r in rows:
    print("g%-2d  %8.1f - %8.1f  gap %s" % r)

print("\ngaps:", [r[3] for r in rows[1:]])
