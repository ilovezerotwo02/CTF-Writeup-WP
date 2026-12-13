import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

def load(p):
    w = wave.open(p, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype='<i2').astype(np.float64) if sw == 2 else np.frombuffer(d, dtype='<i4').astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, 44100

a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')
N = len(a)
print('n=%d rms=%.1f' % (N, np.sqrt((a**2).mean())))

X = np.fft.rfft(a)
f = np.fft.rfftfreq(N, 1/sr)

def notch(f0, w, depth=1.0):
    m = np.abs(f-f0) <= w
    X[m] *= (1-depth)

for f0 in (1549.91, 1901.54):
    notch(f0, 45)
res = np.fft.irfft(X, N)
print('resid rms=%.1f (%.2f%% of orig)' % (np.sqrt((res**2).mean()), 100*np.sqrt((res**2).mean())/np.sqrt((a**2).mean())))

# 残差频谱：0-3000 的谱线
Xr = np.abs(np.fft.rfft(res))
fr = np.fft.rfftfreq(N, 1/sr)
m = (fr > 50) & (fr < 4000)
idx = np.argsort(Xr[m])[-25:][::-1]
print('\ntop residue peaks (0-4000Hz):')
for i in idx:
    print('  %.1f Hz  %.4g' % (fr[m][i], Xr[m][i]))

# 残差 spectrogram 100-140 s
t0, t1 = 100.0, 140.0
s = int(t0*sr); e = int(t1*sr)
seg = res[s:e]
win = 1024; hop = 128
nf = (len(seg)-win)//hop
w = np.hanning(win)
fr2 = np.fft.rfftfreq(win, 1/sr)
mm = (fr2 >= 200) & (fr2 <= 3000)
fsub = fr2[mm]
S = np.zeros((nf, len(fsub)))
for i in range(nf):
    S[i] = np.abs(np.fft.rfft(seg[i*hop:i*hop+win]*w))[mm]
S = 20*np.log10(S+1e-9)
S = np.clip((S-S.max()+80)/80, 0, 1)
img = (S.T[::-1]*255).astype(np.uint8)
im = Image.fromarray(img).resize((3000, 700), Image.BILINEAR)
im.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\resid_100_140.png')
print('\nsaved resid_100_140.png')

# 残差包络（1ms）在 fast 区的 run 统计
hop2 = 44
nf2 = len(res)//hop2
env = np.abs(res[:nf2*hop2]).reshape(nf2, hop2).mean(axis=1)
print('resid env: mean=%.1f p50=%.1f p95=%.1f max=%.1f' % (env.mean(), np.percentile(env,50), np.percentile(env,95), env.max()))
