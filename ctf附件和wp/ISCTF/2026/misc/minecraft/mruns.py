import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def load(path):
    w = wave.open(path, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth(); sr = w.getframerate()
    raw = w.readframes(n); w.close()
    if sw == 2:
        a = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0
    else:
        a = np.frombuffer(raw, dtype='<i4').astype(np.float32) / 2147483648.0
    return a.reshape(-1, ch), sr

def band_env(sig, sr, f0, bw=30.0, fs_out=400.0, nfft=4096):
    hop = max(1, int(round(sr / fs_out)))
    win = np.hanning(nfft).astype(np.float32)
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    lo = np.searchsorted(freqs, max(0, f0 - bw)); hi = np.searchsorted(freqs, f0 + bw) + 1
    nfr = max(0, (len(sig) - nfft) // hop + 1)
    env = np.empty(nfr, dtype=np.float32)
    for i in range(nfr):
        seg = sig[i * hop:i * hop + nfft]
        sp = np.abs(np.fft.rfft(seg * win))[lo:hi]
        env[i] = sp.max()
    return env, sr / hop, hop

def runs(on):
    out = []; cur = bool(on[0]); ln = 1
    for v in on[1:]:
        v = bool(v)
        if v == cur: ln += 1
        else: out.append((cur, ln)); cur = v; ln = 1
    out.append((cur, ln))
    return out

if __name__ == '__main__':
    path = sys.argv[1]; f0 = float(sys.argv[2])
    th = float(sys.argv[3]) if len(sys.argv) > 3 else None
    bw = float(sys.argv[4]) if len(sys.argv) > 4 else 30.0
    a, sr = load(path)
    sig = a.mean(axis=1)
    env, fs, hop = band_env(sig, sr, f0, bw)
    if th is None:
        th = float(np.percentile(env, 85))
    on = env > th
    R = runs(on)
    print('# f0=%.1f th=%.1f fs=%.1f hop=%d runs=%d' % (f0, th, fs, hop, len(R)))
    t = 0.0
    for st, ln in R:
        d = ln * hop / sr * 1000.0
        print('%s %7.1f ms  t=%.2fs' % ('ON ' if st else 'off', d, t))
        t += ln * hop / sr
