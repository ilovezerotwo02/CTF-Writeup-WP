import wave, numpy as np

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
SR = 8000


def runs_of(x, thr=0.02, hop=40, gap=200):
    env = np.sqrt(np.convolve(x * x, np.ones(hop) / hop, 'same'))
    act = env > thr
    idx = np.where(act)[0]
    out = []
    s = idx[0]; p = idx[0]
    for i in idx[1:]:
        if i - p > gap:
            out.append((s, p)); s = i
        p = i
    out.append((s, p))
    return out


def spec(seg, nfft=2048):
    if len(seg) < 256:
        seg = np.pad(seg, (0, 256 - len(seg)))
    f = np.fft.rfftfreq(nfft, 1.0 / SR)
    m = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), nfft))
    return f, m


runs = runs_of(a)
print("=== per-run dominant frequencies (top 4 peaks) ===")
for k, (s, e) in enumerate(runs):
    seg = a[s:e]
    f, m = spec(seg)
    # find local peaks above 5% of max
    thr = m.max() * 0.05
    pk = []
    for i in range(1, len(m) - 1):
        if m[i] > thr and m[i] >= m[i - 1] and m[i] >= m[i + 1]:
            pk.append((m[i], f[i]))
    pk.sort(reverse=True)
    # dedupe close freqs
    sel = []
    for amp, fr in pk:
        if all(abs(fr - g) > 60 for _, g in sel):
            sel.append((amp, fr))
        if len(sel) >= 4:
            break
    fs = " ".join("%5.0fHz(%4.0f%%)" % (fr, 100 * amp / m.max()) for amp, fr in sel)
    print("%3d %7.1f-%7.1f  %s" % (k, s / 8.0, e / 8.0, fs))
