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

def het_env(sig, sr, f0, bw=40.0):
    """Heterodyne to baseband, lowpass with moving average, return envelope at 1 kHz."""
    t = np.arange(len(sig), dtype=np.float64) / sr
    z = sig.astype(np.float64) * np.exp(-2j * np.pi * f0 * t)
    # boxcar lowpass of length sr/bw roughly
    L = max(8, int(sr / (2 * bw)))
    k = np.ones(L) / L
    zi = np.convolve(z.real, k, 'same')
    zq = np.convolve(z.imag, k, 'same')
    env = np.hypot(zi, zq)
    # decimate to 1000 Hz
    step = int(sr // 1000)
    env = env[::step] if step > 1 else env
    return env.astype(np.float32), sr / max(1, step)

def runs_of(on):
    out = []; cur = bool(on[0]); ln = 1
    for v in on[1:]:
        v = bool(v)
        if v == cur: ln += 1
        else: out.append((cur, ln)); cur = v; ln = 1
    out.append((cur, ln))
    return out

if __name__ == '__main__':
    path = sys.argv[1]; f0 = float(sys.argv[2])
    a, sr = load(path)
    sig = a.mean(axis=1)
    env, fs = het_env(sig, sr, f0)
    print('env', len(env), 'fs', fs, 'max', env.max(), 'median', np.median(env), 'mean', env.mean())
    # histogram of log env to find bimodality
    le = np.log10(env + 1e-6)
    hist, edges = np.histogram(le, bins=80)
    for i in range(80):
        if hist[i] > len(le) * 0.002:
            print('  log10env %.2f  %.0f' % ((edges[i] + edges[i + 1]) / 2, hist[i]))
