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

def envelope(sig, sr, f0, bw=60.0, nfft=2048, hop=128):
    win = np.hanning(nfft).astype(np.float32)
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    lo = np.searchsorted(freqs, f0 - bw); hi = np.searchsorted(freqs, f0 + bw)
    nfr = (len(sig) - nfft) // hop
    env = np.empty(nfr, dtype=np.float32)
    idx = np.arange(lo, hi)
    for i in range(nfr):
        seg = sig[i * hop:i * hop + nfft] * win
        sp = np.abs(np.fft.rfft(seg))[idx]
        env[i] = sp.max()
    return env, hop / sr

def runs_of(on, minlen=1):
    out = []; cur = on[0]; ln = 1
    for v in on[1:]:
        if v == cur: ln += 1
        else: out.append((bool(cur), ln)); cur = v; ln = 1
    out.append((bool(cur), ln))
    return out

if __name__ == '__main__':
    path = sys.argv[1]; f0 = float(sys.argv[2]) if len(sys.argv) > 2 else 2207.0
    a, sr = load(path)
    sig = a.mean(axis=1)
    env, dt = envelope(sig, sr, f0)
    print('frames', len(env), 'dt_ms', dt * 1000)
    hist, edges = np.histogram(env, bins=200)
    print('env max', env.max(), 'median', np.median(env), 'p90', np.percentile(env, 90))
    # Otsu
    centers = (edges[:-1] + edges[1:]) / 2
    tot = hist.sum(); w0 = np.cumsum(hist).astype(float); m0 = np.cumsum(hist * centers)
    mt = m0[-1]; w1 = tot - w0
    with np.errstate(divide='ignore', invalid='ignore'):
        var = (mt * w0 / tot - m0) ** 2 / (w0 * w1 / tot ** 2)
    th = centers[int(np.argmax(np.nan_to_num(var)))]
    print('otsu th', th)
    for mult in (0.25, 0.35, 0.5):
        on = env > th * mult if th > 0 else env > env.max() * mult
        print('  mult', mult, 'duty', on.mean(), 'runs', len(runs_of(on)))
    on = env > th
    R = runs_of(on)
    print('--- run seq (first 120) ---')
    print(' '.join(('ON%d' % l) if s else ('off%d' % l) for s, l in R[:120]))
    ons = np.array([l for s, l in R if s]); offs = np.array([l for s, l in R if not s])
    print('ON uniq', sorted(np.unique(ons).tolist()))
    print('OFF uniq', sorted(np.unique(offs).tolist()))
