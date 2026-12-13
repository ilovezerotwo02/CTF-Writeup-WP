import wave, numpy as np, sys
from PIL import Image

path = sys.argv[1]; out = sys.argv[2]
w = wave.open(path, 'rb')
n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
print('dur %.2f' % (len(a)/sr))

# very short windows to resolve fast FSK symbols
win = 256          # 5.8 ms
hop = 64           # 1.45 ms
hann = np.hanning(win)
freqs = np.fft.rfftfreq(win, 1/sr)
W = 2400
nf = (len(a)-win)//hop
S = np.empty((nf, len(freqs)), dtype=np.float32)
for i in range(nf):
    S[i] = np.abs(np.fft.rfft(a[i*hop:i*hop+win]*hann))
Sdb = 20*np.log10(S+1e-9)
band = np.where((freqs >= 400) & (freqs <= 3000))[0]
B = Sdb[:, band]
B -= B.mean(axis=0, keepdims=True)
lo, hi = np.percentile(B, 1), np.percentile(B, 99)
B = np.clip((B-lo)/(hi-lo+1e-9), 0, 1)
img = (B[:, ::-1]*255).astype(np.uint8).T
print('rows', img.shape)
Image.fromarray(img).resize((W, 700), Image.BILINEAR).save(out)
print('saved', out)
