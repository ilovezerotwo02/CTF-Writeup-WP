import wave, numpy as np, sys, json

def load_wav(path):
    w = wave.open(path, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
    data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return data, sr

x, sr = load_wav(sys.argv[1])
print('sr', sr, 'len', len(x), 'dur', len(x)/sr)

# frame-wise peak tracker in 1000-2500 Hz
win = 4096; hop = 2048
freqs = np.fft.rfftfreq(win, 1/sr)
band = (freqs > 800) & (freqs < 3000)
rows = []
hann = np.hanning(win)
for t in range(0, len(x)-win, hop):
    seg = x[t:t+win] * hann
    S = np.abs(np.fft.rfft(seg))
    Sb = S[band]; fb = freqs[band]
    k = np.argmax(Sb)
    rows.append((t/sr, fb[k], Sb[k]))
rows = np.array(rows)
print('frames', len(rows))
# summarize distinct frequencies
vals, counts = np.unique(np.round(rows[:,1]/5)*5, return_counts=True)
order = np.argsort(-counts)
print('top peak freqs (Hz: count):')
for i in order[:25]:
    print('  %7.0f : %d' % (vals[i], counts[i]))
np.save(sys.argv[1] + '.peaks.npy', rows)
