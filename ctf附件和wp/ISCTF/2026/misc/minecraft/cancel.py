import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

def load(p):
    w = wave.open(p, 'rb'); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype='<i2').astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, 44100

a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')
N = len(a)
F1, F2 = 1549.9102, 1901.5415
win, hop = 2048, 256
w = np.hanning(win)
t = np.arange(win)/sr

# 设计矩阵固定 -> 伪逆只算一次
B = np.stack([np.sin(2*np.pi*F1*t), np.cos(2*np.pi*F1*t),
              np.sin(2*np.pi*F2*t), np.cos(2*np.pi*F2*t),
              np.ones(win), t], axis=1)      # (win,6)
P = np.linalg.pinv(B)                        # (6,win)

nfr = (N - win)//hop + 1
print('frames=%d' % nfr)

res = np.zeros(N)
wsum = np.zeros(N)
CH = 3000
for s in range(0, nfr, CH):
    e = min(s+CH, nfr)
    idx = np.arange(s, e)
    fr = np.stack([a[i*hop:i*hop+win] for i in idx])      # (m,win)
    frw = fr * w
    coef = frw @ P.T                                      # (m,6)
    rec = coef @ B.T                                      # (m,win)
    resid = (frw - rec) * w                               # 再次加窗做 WOLA
    for k, i in enumerate(idx):
        o = i*hop
        res[o:o+win] += resid[k]
        wsum[o:o+win] += w*w
nz = wsum > 1e-9
res[nz] /= wsum[nz]
res[~nz] = 0

r0 = np.sqrt((a**2).mean()); r1 = np.sqrt((res**2).mean())
print('orig rms=%.1f  resid rms=%.1f  (%.3f%%)' % (r0, r1, 100*r1/r0))
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\res_cancel.npy', res)

# 每秒残差 rms，找异常段
sec = N//sr
per = np.array([np.sqrt((res[i*sr:(i+1)*sr]**2).mean()) for i in range(sec)])
print('\nper-second resid rms: mean=%.2f p50=%.2f p95=%.2f max=%.2f (at %ds)' %
      (per.mean(), np.percentile(per,50), np.percentile(per,95), per.max(), int(per.argmax())))
top = np.argsort(per)[-25:][::-1]
print('top-25 loud seconds: ' + ', '.join('%d:%.1f' % (i, per[i]) for i in sorted(top)))

# 残差谱线
Xr = np.abs(np.fft.rfft(res)); fr = np.fft.rfftfreq(N, 1/sr)
m = (fr > 60) & (fr < 6000)
idx = np.argsort(Xr[m])[-20:][::-1]
print('\ntop resid peaks 60-6000Hz:')
for i in idx: print('  %.1f Hz  %.4g' % (fr[m][i], Xr[m][i]))

# 全长残差频谱图 0-4000
W2, H2 = 4000, 900
hop2 = max(1, (N-win)//W2)
cols = []
for c in range(W2):
    o = c*hop2
    if o+win > N: o = N-win
    S = np.abs(np.fft.rfft(res[o:o+win]*w))
    cols.append(S[:int(4000/(sr/win))+1])
S = np.stack(cols, axis=1)
S = 20*np.log10(S+1e-9)
lo, hi = np.percentile(S, 40), S.max()
S = np.clip((S-lo)/(hi-lo), 0, 1)
img = (S[::-1]*255).astype(np.uint8)
Image.fromarray(img).resize((W2, H2), Image.BILINEAR).save(
    r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\resid_full_0_4000.png')
print('\nsaved resid_full_0_4000.png  (x: 0-%.1fs, y: 0-4000Hz)' % (W2*hop2/sr))
