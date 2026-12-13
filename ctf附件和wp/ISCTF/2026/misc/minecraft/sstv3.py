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

def resample_fft(x, sr, nsr):
    n = int(round(len(x)*nsr/sr))
    X = np.fft.rfft(x, n)
    y = np.fft.irfft(X, n)
    return y * (nsr/sr)

nsr = 4000
x = resample_fft(a, sr, nsr)
print('nsr=%d len=%d dur=%.3f' % (nsr, len(x), len(x)/nsr))

def trace(t0, t1, win_ms=12.0, hop_ms=1.0, lo=600, hi=2800, zpad=16384):
    win = int(win_ms*nsr/1000); hop = int(hop_ms*nsr/1000)
    s = int(t0*nsr); e = int(t1*nsr)
    seg = x[s:e]
    nf = (len(seg)-win)//hop
    w = np.hanning(win)
    fr = np.fft.rfftfreq(zpad, 1/nsr)
    m = (fr >= lo) & (fr <= hi)
    fsub = fr[m]
    out = np.zeros(nf); pw = np.zeros(nf)
    for i in range(nf):
        S = np.abs(np.fft.rfft(seg[i*hop:i*hop+win]*w, zpad))[m]
        j = int(np.argmax(S))
        out[i] = fsub[j]; pw[i] = S[j]
    return out, pw, t0 + np.arange(nf)*hop/nsr

# 看一个 fast 区间
f, p, tt = trace(105.0, 106.0, win_ms=12.0, hop_ms=1.0)
print('=== 105.0-106.0 ===')
print('freq unique-ish (rounded to 5Hz):')
u, c = np.unique(np.round(f/5)*5, return_counts=True)
for uu, cc in zip(u, c):
    if cc >= 5: print('  %6.0f Hz : %4d ms' % (uu, cc))
print('\ntrace first 300 ms:')
print('  ' + ' '.join('%.0f' % v for v in f[:300]))
print('\ntrace 300-600 ms:')
print('  ' + ' '.join('%.0f' % v for v in f[300:600]))
