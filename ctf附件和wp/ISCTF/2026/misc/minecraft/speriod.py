import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def load(p):
    w = wave.open(p, 'rb'); n = w.getnframes(); ch = w.getnchannels()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype='<i2').astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, 44100

a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')
N = len(a)
X = np.fft.rfft(a); fq = np.fft.rfftfreq(N, 1/sr)

# 1200Hz 同步带包络，1ms
x = np.fft.irfft(X*((fq >= 1150) & (fq <= 1265)).astype(float), N)
hop = 44
nf = N//hop
es = np.sqrt(np.array([(x[k*hop:(k+1)*hop]**2).mean() for k in range(nf)]))
print('sync band: n=%d max=%.1f mean=%.1f p50=%.1f p90=%.1f p98=%.1f p99.5=%.1f'
      % (nf, es.max(), es.mean(), np.percentile(es,50), np.percentile(es,90),
         np.percentile(es,98), np.percentile(es,99.5)))

# 包络自相关（找同步周期）
e = es - es.mean()
ac = np.correlate(e, e, 'full')[len(e)-1:]
ac /= ac[0]
print('\nsync-envelope autocorrelation peaks (lag in ms, 400..1400):')
best = []
for lag in range(400, 1400):
    if ac[lag] > ac[lag-1] and ac[lag] > ac[lag+1]:
        best.append((ac[lag], lag))
best.sort(reverse=True)
for c, lag in best[:10]:
    print('   lag=%4d ms  corr=%.4f' % (lag, c))
