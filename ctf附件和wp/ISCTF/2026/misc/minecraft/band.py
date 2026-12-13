import wave, numpy as np, sys

path = sys.argv[1]
w = wave.open(path, 'rb')
n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
if ch > 1:
    a = a.reshape(-1, ch).mean(axis=1)
print('sr', sr, 'dur', len(a)/sr)

win = 1024
hop = 512
freqs = np.fft.rfftfreq(win, 1/sr)
hann = np.hanning(win)
nf = (len(a) - win)//hop
S = np.empty((nf, len(freqs)), dtype=np.float32)
for i in range(nf):
    seg = a[i*hop:i*hop+win]*hann
    S[i] = np.abs(np.fft.rfft(seg))
Sdb = 20*np.log10(S+1e-6)
print('frames', nf, 'bins', len(freqs), 'fps %.2f' % (sr/hop))

# band envelope analysis: for each of 200 log bands, compute envelope, measure bimodality/digitalness
def env_stats(e):
    e = e - e.mean()
    if e.std() < 1e-6: return 0,0,0
    e = e/e.std()
    # skew/kurtosis of normalized env: digital signals are bimodal -> high |kurtosis|
    k = (e**4).mean()
    return e.std(), k, np.abs(np.mean(e**3))

nbands = 220
edges = np.linspace(0, len(freqs)-1, nbands+1).astype(int)
rows = []
for b in range(nbands):
    lo, hi = edges[b], edges[b+1]
    if hi <= lo: continue
    e = Sdb[:, lo:hi].max(axis=1)
    s, k, sk = env_stats(e)
    rows.append((freqs[lo], freqs[hi-1], e.mean(), s, k, sk))
rows.sort(key=lambda r: -r[4])
print('top kurtosis bands (lo Hz, hi Hz, mean dB, envstd, kurt, |skew|):')
for r in rows[:15]:
    print('  %7.0f-%7.0f  mean %6.1f  std %5.2f  kurt %7.2f  skew %5.2f' % r)
