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
x = np.fft.irfft(X*((fq >= 1150) & (fq <= 1265)).astype(float), N)
hop = 44
nf = N//hop
es = np.array([np.sqrt((x[k*hop:(k+1)*hop]**2).mean()) for k in range(nf)])
print('es: p50=%.0f p90=%.0f p95=%.0f p99=%.0f p99.5=%.0f max=%.0f' %
      (*np.percentile(es,[50,90,95,99,99.5]), es.max()))

for P in (99.0, 99.3, 99.5, 99.7):
    th = np.percentile(es, P)
    raw = []
    i = 0
    while i < nf:
        if es[i] > th:
            j = i
            while j+1 < nf and es[j+1] > th: j += 1
            raw.append((i + int(np.argmax(es[i:j+1])), es[i:j+1].max(), j-i+1))
            i = j+1
        else:
            i += 1
    ts = [r[0] for r in raw]
    d = np.diff(ts)
    q = np.round(d).astype(int)
    u, c = np.unique(q, return_counts=True)
    print('\nP=%.1f  th=%.0f  raw=%d' % (P, th, len(raw)))
    print('  intervals: ' + ', '.join('%d:%d' % (u[k], c[k]) for k in np.argsort(c)[::-1][:12]))
    print('  widths(ms, first 25): ' + ' '.join(str(w) for _, _, w in raw[:25]))
    print('  strengths(first 12): ' + ' '.join('%.0f' % s for _, s, _ in raw[:12]))
