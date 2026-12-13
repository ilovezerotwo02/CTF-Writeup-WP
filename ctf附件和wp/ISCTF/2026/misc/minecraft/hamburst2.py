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

# 50ms 窗 STFT，看 2k-8k 的宽带能量随时间
win = 2048   # 46.4 ms
hop = 256    # 5.8 ms
nf = (len(a) - win)//hop
w = np.hanning(win)
freqs = np.fft.rfftfreq(win, 1/sr)
m_hi = (freqs >= 2100) & (freqs <= 9000)
m_car = (freqs >= 1400) & (freqs <= 2000)
m_low = (freqs < 1200)

hi = np.zeros(nf); car = np.zeros(nf); tot = np.zeros(nf)
for i in range(nf):
    seg = a[i*hop:i*hop+win]*w
    S = np.abs(np.fft.rfft(seg))
    hi[i] = np.sqrt((S[m_hi]**2).mean())
    car[i] = np.sqrt((S[m_car]**2).mean())
    tot[i] = np.sqrt((S**2).mean())

t = np.arange(nf)*hop/sr
print('frames=%d dur=%.3f' % (nf, len(a)/sr))
for nm, x in (('hi 2.1-9k', hi), ('carrier 1.4-2k', car), ('total', tot)):
    print('%-16s min=%.1f mean=%.1f max=%.1f cv=%.3f' % (nm, x.min(), x.mean(), x.max(), x.std()/x.mean()))

# burst 检测：hi/car 比值
r = hi/np.maximum(car, 1e-9)
print('\nhi/car ratio: min=%.4f mean=%.4f max=%.4f' % (r.min(), r.mean(), r.max()))
h, e = np.histogram(r, bins=30)
print('ratio hist:')
for i in range(30):
    if h[i] > nf*0.002: print('  %.4f-%.4f : %d (%.2f%%)' % (e[i], e[i+1], h[i], 100*h[i]/nf))

np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\hi_r.npy', r)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\hi_t.npy', t)
np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\hi_raw.npy', hi)

# 前 20 秒的 ratio 采样
print('\nfirst 20s ratio (every 10 frames):')
for i in range(0, min(nf, int(20/hop*sr)), 10):
    print('  %.3f %.4f' % (t[i], r[i]))
