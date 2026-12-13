#!/usr/bin/env python3
# hf2.py -- (a) proper autocorr scan on high-passed signal (defeat bass dominance)
#           (b) HF 8.1-16k comb structure
#           (c) raw-sample bitmap rendering at divisor widths
import numpy as np, zlib, struct, os, sys

W = '/home/zerotwo/isctf4/vs/'
raw = open(W+'out2.wav','rb').read()
pcm = np.frombuffer(raw[44:], dtype='<i2').reshape(-1,2).astype(np.float64)
L = pcm[:,0]; R = pcm[:,1]
S = (L+R)/2.0; D = (L-R)/2.0
N = len(S)
sr = 48000.0
print("frames", N, "dur", N/sr)

def write_png(path, arr):
    """arr: 2D uint8"""
    h, w = arr.shape
    rows = b''.join(b'\x00' + arr[i].tobytes() for i in range(h))
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 0, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(rows, 6))
    png += chunk(b'IEND', b'')
    open(path,'wb').write(png)

# ---------- (a) high-pass then autocorrelation ----------
def bandpass(x, lo, hi, sr):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0/sr)
    m = np.ones_like(f)
    if lo > 0:
        m = m * (1/(1+np.exp(-(f-lo)/(lo*0.02+0.5))))
    if hi < sr/2:
        m = m * (1/(1+np.exp((f-hi)/(hi*0.02+0.5))))
    return np.fft.irfft(X*m, n=len(x))

for tag, lo, hi in [("S hp200", 200, 16000), ("D hp200", 200, 16000),
                    ("S 300-3400", 300, 3400), ("D 300-3400", 300, 3400)]:
    src = S if tag.startswith("S") else D
    x = bandpass(src, lo, hi, sr)
    x = x - x.mean()
    # FFT autocorrelation, normalized
    n = len(x)
    nfft = 1 << (2*n-1).bit_length()
    X = np.fft.rfft(x, nfft)
    ac = np.fft.irfft(X*np.conj(X), nfft)[:40000]
    ac = ac / ac[0]
    print(f"\n=== {tag}: autocorr scan lag 1..40000 ===")
    # local z-score against a smoothed baseline
    seg = ac[8:40000]
    k = 401
    ker = np.ones(k)/k
    base = np.convolve(seg, ker, mode='same')
    dev = seg - base
    # robust sd
    sd = np.median(np.abs(dev)) * 1.4826 + 1e-12
    z = dev/sd
    top = np.argsort(z)[-15:][::-1]
    print("  top peaks (lag, ac, z):")
    for i in top:
        print(f"    lag {i+8:6d}  ac {seg[i]:+.6f}  z {z[i]:7.2f}")

# ---------- (b) HF comb ----------
print("\n=== HF 8100-16000 Hz long-term average spectrum (whole 192s) ===")
X = np.fft.rfft(S)
f = np.fft.rfftfreq(N, 1.0/sr)
m = (f >= 8100) & (f <= 16000)
Fm = np.abs(X[m]); fm = f[m]
print(f"  bins {len(Fm)}  df {fm[1]-fm[0]:.6f} Hz")
# smooth-subtract to find discrete tones
k = 201
sm = np.convolve(Fm, np.ones(k)/k, mode='same')
res = Fm - sm
sd = np.median(np.abs(res))*1.4826 + 1e-9
z = res/sd
idx = np.argsort(z)[-40:][::-1]
print("  top 40 discrete tones (freq, amp, z):")
pk = []
for i in idx:
    if z[i] > 6:
        pk.append((fm[i], Fm[i], z[i]))
        print(f"    {fm[i]:10.2f} Hz  amp {Fm[i]:14.1f}  z {z[i]:7.2f}")
if len(pk) > 3:
    fs = sorted(p[0] for p in pk)
    d = np.diff(fs)
    print("  consecutive spacings:", [f"{x:.2f}" for x in d])
    print(f"  spacing median {np.median(d):.2f}  min {d.min():.2f} max {d.max():.2f}")

# per-100Hz band energy in HF, and how bursty
print("\n=== HF per-100Hz band: energy% and burstiness ===")
for lo in range(8100, 16000, 500):
    mm = (f>=lo)&(f<lo+500)
    e = (Fm[mm]**2).sum()
    print(f"  {lo}-{lo+500}: {e:.3e}")

# ---------- (c) raw sample bitmap at divisor widths ----------
print("\n=== raw-sample bitmap at divisor widths ===")
divs = []
for w in range(64, 4001):
    if N % w == 0:
        divs.append(w)
print("  divisor widths:", divs)
# neighbor-correlation test: corr(v[i], v[i+w]) on high-passed signal
xh = bandpass(S, 200, 16000, sr)
xh = (xh - xh.mean())
xh8 = np.clip(xh/ (np.abs(xh).std()+1e-9) * 40 + 128, 0, 255).astype(np.uint8)
print("  candidate widths -> corr(v[i], v[i+w])")
rows = []
for w in divs:
    a = xh[:-w]; b = xh[w:]
    c = np.corrcoef(a[::7], b[::7])[0,1]
    rows.append((c, w, N//w))
rows.sort(reverse=True)
for c,w,h in rows[:12]:
    print(f"    W={w:5d} H={h:6d}  corr {c:+.5f}")
# render top-3 divisor widths using the actual int16 high byte
for c,w,h in rows[:3]:
    if h > 20000: 
        print(f"    skip render W={w} H={h} too tall")
        continue
    v = L.reshape(h, w)
    img = np.clip((v/256.0)+128, 0, 255).astype(np.uint8)
    p = W+f'RAW_W{w}.png'
    write_png(p, img)
    print(f"    wrote {p} ({w}x{h})")

# ---------- (d) HF band comb: fine structure at 1 Hz resolution over 8100-8600 ----------
print("\n=== zoom 8100-8400 Hz at 0.05Hz-ish resolution ===")
seg = S[:48000*8]  # 8 s
Xs = np.abs(np.fft.rfft(seg))
fs2 = np.fft.rfftfreq(len(seg), 1.0/sr)
mm = (fs2>=8100)&(fs2<=8400)
vv = Xs[mm]; ff = fs2[mm]
i2 = np.argsort(vv)[-10:][::-1]
for i in i2:
    print(f"    {ff[i]:10.3f} Hz  {vv[i]:.1f}")
print(f"  df = {fs2[1]-fs2[0]:.6f} Hz")
