import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def load(p):
    w = wave.open(p, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype='<i2').astype(np.float64) if sw == 2 else np.frombuffer(d, dtype='<i4').astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, 44100

a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')

# 降到 8000 Hz（SSTV 带宽 <3kHz）
from math import gcd
def resample(x, sr, nsr):
    # 简单 FFT 重采样
    X = np.fft.rfft(x)
    n = int(len(x)*nsr/sr)
    Y = np.fft.rfft(x, n)
    return np.fft.irfft(Y, n)*n/len(x)

nsr = 8000
x = resample(a, sr, nsr)
print('resampled len=%d nsr=%d dur=%.3f' % (len(x), nsr, len(x)/nsr))

# FIR bandpass 900-2600（用频域掩码）
X = np.fft.rfft(x)
f = np.fft.rfftfreq(len(x), 1/nsr)
X[(f < 900) | (f > 2600)] = 0
xp = np.fft.irfft(X, len(x))

# Hilbert
N = len(xp)
Xh = np.fft.fft(xp)
h = np.zeros(N); h[0] = 1
if N % 2 == 0:
    h[N//2] = 1; h[1:N//2] = 2
else:
    h[1:(N+1)//2] = 2
z = np.fft.ifft(Xh*h)
inst = np.angle(z[1:]*np.conj(z[:-1]))*(nsr/(2*np.pi))
amp = np.abs(z)[1:]

print('inst freq: min=%.1f max=%.1f mean=%.1f std=%.1f' % (inst.min(), inst.max(), inst.mean(), inst.std()))

# 只保留 amp 足够大的部分
thr = np.percentile(amp, 30)
good = amp > thr
print('good frac=%.3f' % good.mean())

for (t0, t1) in [(60.0, 61.0), (105.0, 106.0), (150.0, 151.0)]:
    s = int(t0*nsr); e = int(t1*nsr)
    fi = inst[s:e]
    print('\n=== %.1f-%.1f s ===' % (t0, t1))
    print('mean=%.1f std=%.1f min=%.1f max=%.1f' % (fi.mean(), fi.std(), fi.min(), fi.max()))
    # 4ms 平均
    k = int(0.004*nsr)
    n2 = len(fi)//k
    m = fi[:n2*k].reshape(n2, k).mean(axis=1)
    print('4ms avg (first 200):')
    print('  ' + ' '.join('%.0f' % v for v in m[:200]))

np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\inst.npy', inst)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\amp.npy', amp)
print('\nnsr=%d' % nsr)
