import wave, numpy as np, sys
from PIL import Image

path = sys.argv[1]; out = sys.argv[2]
fmin = float(sys.argv[3]); fmax = float(sys.argv[4])
W = int(sys.argv[5]) if len(sys.argv) > 5 else 2000
win = int(sys.argv[6]) if len(sys.argv) > 6 else 2048

w = wave.open(path, 'rb')
n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
if ch > 1: a = a.reshape(-1, ch).mean(axis=1)

hop = max(1, (len(a) - win) // W)
hann = np.hanning(win)
freqs = np.fft.rfftfreq(win, 1/sr)
band = np.where((freqs >= fmin) & (freqs <= fmax))[0]
nf = (len(a) - win)//hop + 1
S = np.empty((len(band), nf), dtype=np.float32)
for i in range(nf):
    seg = a[i*hop:i*hop+win]*hann
    S[:, i] = np.abs(np.fft.rfft(seg))[band]
Sdb = 20*np.log10(S + 1e-9)

# per-frequency median subtraction to flatten music
base = np.median(Sdb, axis=1, keepdims=True)
D = Sdb - base
lo, hi = np.percentile(D, 2), np.percentile(D, 99.5)
D = np.clip((D - lo)/(hi - lo + 1e-9), 0, 1)
img = (D[::-1]*255).astype(np.uint8)   # flip so low freq at bottom
print('frames', nf, 'rows', len(band), 'hop', hop, 'dur %.1f' % (len(a)/sr))
print('freq range', freqs[band[0]], freqs[band[-1]])
Image.fromarray(img).resize((W, min(1000, len(band)*2)), Image.BILINEAR).save(out)
print('saved', out)
