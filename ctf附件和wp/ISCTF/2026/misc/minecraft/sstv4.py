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
print('n=%d sr=%d' % (len(a), sr))

# FFT 带通 1300-2500
X = np.fft.rfft(a)
f = np.fft.rfftfreq(len(a), 1/sr)
X[(f < 1300) | (f > 2500)] = 0
bp = np.fft.irfft(X, len(a))

# 解析信号
N = len(bp)
Xb = np.fft.fft(bp)
h = np.zeros(N); h[0] = 1
if N % 2 == 0:
    h[N//2] = 1; h[1:N//2] = 2
else:
    h[1:(N+1)//2] = 2
z = np.fft.ifft(Xb*h)
ph = np.unwrap(np.angle(z))
inst = np.gradient(ph) * sr / (2*np.pi)   # Hz per sample
amp = np.abs(z)
print('inst: min=%.1f max=%.1f mean=%.2f' % (inst.min(), inst.max(), inst.mean()))

# 平滑到 2.27 ms (100 sample)
D = 100
n2 = len(inst)//D
fi = inst[:n2*D].reshape(n2, D).mean(axis=1)
am = amp[:n2*D].reshape(n2, D).mean(axis=1)
fs = sr/D
print('decimated rate=%.2f Hz (%.3f ms/frame), frames=%d' % (fs, 1000/fs, n2))

# 直方图（只看有信号的帧）
good = am > np.percentile(am, 25)
print('good frac=%.3f' % good.mean())
h, e = np.histogram(fi[good], bins=50, range=(1200, 2600))
print('inst freq hist (good frames):')
for i in range(50):
    if h[i] > good.sum()*0.005:
        print('  %6.0f-%6.0f : %6d (%.2f%%)' % (e[i], e[i+1], h[i], 100*h[i]/good.sum()))

# 打印 105.00-105.15 s 轨迹
s = int(105.0*fs); e2 = int(105.15*fs)
print('\n105.000-105.150 s trajectory (2.27ms steps):')
print('  ' + ' '.join('%.0f' % v for v in fi[s:e2]))

# 渲染时间-频率图
t0, t1 = 102.0, 138.0
s = int(t0*fs); e2 = int(t1*fs)
sub = fi[s:e2]; suba = am[s:e2]
W = 3000
img = np.zeros((500, W), dtype=np.uint8)
for x in range(W):
    i0 = int(x*len(sub)/W); i1 = int((x+1)*len(sub)/W)
    if i1 <= i0: i1 = i0+1
    seg = sub[i0:i1]
    for v in seg:
        y = int((v-1200)/(2600-1200)*499)
        if 0 <= y < 500:
            img[499-y, x] = 255
Image.fromarray(img).save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\ham_tf_102.png')
print('\nsaved ham_tf_102.png (x=102-138s, y=1200-2600Hz)')
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\fi.npy', fi)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\am.npy', am)
print('fs=%.3f' % fs)
