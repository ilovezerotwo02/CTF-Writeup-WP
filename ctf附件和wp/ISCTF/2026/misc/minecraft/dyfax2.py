import sys, numpy as np, wave
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets'

def load(name):
    w = wave.open(P + '\\' + name, 'rb'); sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    w.close(); return a, sr

a, sr = load('dy.wav')
N = len(a); print('dy n=%d sr=%d dur=%.2f' % (N, sr, N / sr))
A = np.fft.rfft(a); fq = np.fft.rfftfreq(N, 1.0 / sr)

def band(lo, hi):
    B = np.zeros_like(A); m = (fq >= lo) & (fq <= hi); B[m] = A[m]
    return np.fft.irfft(B, N)

s = band(1150, 1265)
k = sr // 1000; n2 = N // k
e = (s[:n2 * k].reshape(-1, k) ** 2).sum(axis=1)
print('sync env: mean %.1f p50 %.1f p90 %.1f p98 %.1f p99.5 %.1f max %.1f'
      % (e.mean(), np.percentile(e, 50), np.percentile(e, 90), np.percentile(e, 98), np.percentile(e, 99.5), e.max()))

for th_pct in (98, 99, 99.5):
    th = np.percentile(e, th_pct)
    on = e > th
    idx = np.flatnonzero(np.diff(on.astype(int)) == 1) + 1
    if len(idx) > 2:
        d = np.diff(idx)
        d = d[d > 100]
        print('th p%.1f=%.0f  pulses=%d' % (th_pct, th, len(idx)), end='')
        if len(d):
            print('  intervals median %.0f  hist %s' % (np.median(d), np.round(np.percentile(d, [10, 50, 90])).astype(int)))
        else:
            print()

# 自相关找行周期
z = e - e.mean()
ac = np.correlate(z, z, 'full')[len(z) - 1:]
ac /= ac[0]
top = np.argsort(ac[200:3000])[::-1][:10] + 200
print('acf peaks (lag_ms, corr):', [(int(l), round(float(ac[l]), 4)) for l in top])
