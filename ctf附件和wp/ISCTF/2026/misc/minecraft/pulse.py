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

# FFT 带通 2200-8000（避开双载波和其裙边）
X = np.fft.rfft(a); f = np.fft.rfftfreq(N, 1/sr)
bp = ((f >= 2250) & (f <= 8000)).astype(float)
hi = np.fft.irfft(X*bp, N)

# 1 ms 能量的平方包络
hop = 44
nf = N//hop
e = (hi[:nf*hop].reshape(nf, hop)**2).mean(axis=1)
e = np.sqrt(e)
print('hi env: mean=%.2f p50=%.2f p95=%.2f max=%.2f' % (e.mean(), np.percentile(e,50), np.percentile(e,95), e.max()))

th = np.percentile(e, 97)
print('th(=p97)=%.2f  onsets(ms) count=%d' % (th, int((e>th).sum())))

# 找局部极大作为脉冲中心
idx = []
i = 0
while i < nf:
    if e[i] > th:
        j = i
        while j+1 < nf and e[j+1] > th: j += 1
        pk = i + int(np.argmax(e[i:j+1]))
        idx.append(pk)
        i = j+1
    else:
        i += 1
print('pulses=%d' % len(idx))
t = np.array(idx)/1000.0
d = np.diff(t)
print('first 40 pulses t: ' + ' '.join('%.3f' % x for x in t[:40]))
print('first 39 intervals ms: ' + ' '.join('%.0f' % (x*1000) for x in d[:39]))

# 间隔直方图（ms，按 1ms 桶）
q = np.round(d*1000).astype(int)
u, c = np.unique(q, return_counts=True)
print('\ninterval histogram (top 30):')
for k in np.argsort(c)[::-1][:30]:
    print('  %4d ms : %d' % (u[k], c[k]))

# 只看 fast 区
for (A, B) in ((60, 92), (102, 138), (148, 180)):
    sel = (t >= A) & (t <= B)
    tt = t[sel]; dd = np.diff(tt)
    qq = np.round(dd*1000).astype(int)
    uu, cc = np.unique(qq, return_counts=True)
    print('\n--- fast %d-%d s: %d pulses, intervals %d' % (A, B, len(tt), len(dd)))
    print('   ' + ', '.join('%dms:%d' % (uu[k], cc[k]) for k in np.argsort(cc)[::-1][:14]))
