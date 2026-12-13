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

def track(t0, t1, win_ms=8.0, hop_ms=1.0, lo=800, hi=2600):
    win = int(win_ms*sr/1000); hop = int(hop_ms*sr/1000)
    s0 = int(t0*sr); s1 = int(t1*sr)
    seg = a[s0:s1]
    nf = (len(seg)-win)//hop
    w = np.hanning(win)
    freqs = np.fft.rfftfreq(win, 1/sr)
    m = (freqs >= lo) & (freqs <= hi)
    fsub = freqs[m]
    out = np.zeros(nf); amp = np.zeros(nf)
    for i in range(nf):
        S = np.abs(np.fft.rfft(seg[i*hop:i*hop+win]*w))[m]
        j = int(np.argmax(S))
        out[i] = fsub[j]; amp[i] = S[j]
    return out, amp, t0 + np.arange(nf)*hop/sr

for (t0, t1) in [(60, 64), (105, 109), (150, 154)]:
    f, am, tt = track(t0, t1)
    print('=== %.1f-%.1f s : %d frames ===' % (t0, t0+4, len(f)))
    print('freq min=%.1f max=%.1f mean=%.1f std=%.1f' % (f.min(), f.max(), f.mean(), f.std()))
    h, e = np.histogram(f, bins=40, range=(800, 2600))
    print('freq hist:')
    for i in range(40):
        if h[i] > len(f)*0.01:
            print('  %6.1f-%6.1f : %5d (%.1f%%)' % (e[i], e[i+1], h[i], 100*h[i]/len(f)))
    print('first 120 frames (freq):')
    print('  ' + ' '.join('%.0f' % x for x in f[:120]))
    print()
