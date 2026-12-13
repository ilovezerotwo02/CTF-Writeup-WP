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

# ---------- A. 1200 Hz 同步脉冲检测 ----------
def band_env(f_lo, f_hi, win_ms=2.0, hop_ms=1.0):
    X = np.fft.rfft(a); fq = np.fft.rfftfreq(N, 1/sr)
    bp = ((fq >= f_lo) & (fq <= f_hi)).astype(float)
    x = np.fft.irfft(X*bp, N)
    win = int(win_ms*sr/1000); hop = int(hop_ms*sr/1000)
    nf = (N-win)//hop
    tt = np.arange(win)/sr
    # 该带内多频点能量（矩形带能量，不用单频点）
    e = np.zeros(nf)
    for k in range(nf):
        s = x[k*hop:k*hop+win]
        e[k] = np.sqrt((s*s).mean())
    return e, hop_ms

e_sync, _ = band_env(1150, 1260)
print('sync band env: mean=%.1f p50=%.1f p95=%.1f p99=%.1f max=%.1f' %
      (e_sync.mean(), *np.percentile(e_sync, [50, 95, 99]), e_sync.max()))

th = np.percentile(e_sync, 99.0)
print('th=p99=%.2f' % th)
peaks = []
i = 0
nf = len(e_sync)
while i < nf:
    if e_sync[i] > th:
        j = i
        while j+1 < nf and e_sync[j+1] > th: j += 1
        peaks.append(i + int(np.argmax(e_sync[i:j+1])))
        i = j+1
    else:
        i += 1
t = np.array(peaks)/1000.0
print('sync pulses=%d' % len(t))
if len(t) > 2:
    d = np.diff(t)*1000
    print('first 30 pulse times: ' + ' '.join('%.3f' % v for v in t[:30]))
    print('first 29 intervals ms: ' + ' '.join('%.1f' % v for v in d[:29]))
    q = np.round(d).astype(int)
    u, c = np.unique(q, return_counts=True)
    print('interval hist top15: ' + ', '.join('%d:%d' % (u[k], c[k]) for k in np.argsort(c)[::-1][:15]))

# ---------- B. 瞬时频率（Hilbert, 1000-2600 带通） ----------
X = np.fft.rfft(a); fq = np.fft.rfftfreq(N, 1/sr)
bp = ((fq >= 1000) & (fq <= 2600)).astype(float)
x = np.fft.irfft(X*bp, N)
Xa = np.fft.fft(x)
h = np.zeros(N); h[0] = 1
if N % 2 == 0:
    h[1:N//2] = 2; h[N//2] = 1
else:
    h[1:(N+1)//2] = 2
ana = np.fft.ifft(Xa*h)
ph = np.unwrap(np.angle(ana))
inst = np.gradient(ph) * sr/(2*np.pi)
amp = np.abs(ana)

# 降采样到 1 ms
dec = 44
nf2 = N//dec
fi = inst[:nf2*dec].reshape(nf2, dec).mean(axis=1)
fa = amp[:nf2*dec].reshape(nf2, dec).mean(axis=1)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\fi1ms.npy', fi)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\fa1ms.npy', fa)
print('\ninst freq: min=%.0f max=%.0f mean=%.1f' % (fi.min(), fi.max(), fi.mean()))
h2, ed = np.histogram(fi, bins=40, range=(800, 2600))
print('inst freq hist (1000-2600):')
for k in range(len(h2)):
    if h2[k] > len(fi)*0.005:
        print('  %5.0f-%5.0f Hz : %d (%.2f%%)' % (ed[k], ed[k+1], h2[k], 100*h2[k]/len(fi)))
