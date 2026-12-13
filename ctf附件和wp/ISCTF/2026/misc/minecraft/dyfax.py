import sys, numpy as np, wave
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets'

def load(name):
    w = wave.open(P + '\\' + name, 'rb'); sr = w.getframerate(); n = w.getnframes()
    ch = w.getnchannels()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    w.close()
    return a, sr

for name in ('dy.wav', 'ham.wav'):
    a, sr = load(name)
    N = len(a)
    print('\n=== %s  n=%d sr=%d  dur=%.2f s ===' % (name, N, sr, N / sr))
    A = np.fft.rfft(a)
    fq = np.fft.rfftfreq(N, 1.0 / sr)
    # 三条 WEFAX 基准带
    for lo, hi, tag in ((1150, 1265, 'sync 1200'), (1450, 1560, 'black 1500'),
                        (1840, 1960, 'gray 1900'), (2230, 2360, 'white 2300')):
        B = np.zeros_like(A)
        m = (fq >= lo) & (fq <= hi)
        B[m] = A[m]
        s = np.fft.irfft(B, N)
        # 1ms 能量
        k = sr // 1000
        n2 = N // k
        e = (s[:n2 * k].reshape(-1, k) ** 2).sum(axis=1)
        print('  band %-12s rms=%.1f  env mean=%.1f p50=%.1f p98=%.1f max=%.1f'
              % (tag, np.sqrt((s ** 2).mean()), e.mean(), np.percentile(e, 50),
                 np.percentile(e, 98), e.max()))
