import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

MORSE = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F',
    '--.': 'G', '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L',
    '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
    '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
    '-.--': 'Y', '--..': 'Z',
    '-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4',
    '.....': '5', '-....': '6', '--...': '7', '---..': '8', '----.': '9',
    '..--..': '?', '-..-.': '/', '-....-': '-', '-.--.': '(', '-.--.-': ')',
    '.-.-.-': '.', '--..--': ',', '---...': ':', '-.-.-.': ';', '..--.-': '_',
    '.----.': "'", '.-..-.': '"', '.--.-.': '@', '-...-': '=', '.-.-.': '+',
}

def load(path):
    w = wave.open(path, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth(); sr = w.getframerate()
    raw = w.readframes(n); w.close()
    if sw == 2:
        a = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0
    else:
        a = np.frombuffer(raw, dtype='<i4').astype(np.float32) / 2147483648.0
    return a.reshape(-1, ch), sr

def band_env(sig, sr, f0, bw=40.0, fs_out=400.0):
    """FFT per block, take max magnitude within +-bw of f0."""
    nfft = 4096
    hop = max(1, int(round(sr / fs_out)))
    win = np.hanning(nfft).astype(np.float32)
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    lo = np.searchsorted(freqs, max(0, f0 - bw)); hi = np.searchsorted(freqs, f0 + bw) + 1
    nfr = max(0, (len(sig) - nfft) // hop + 1)
    env = np.empty(nfr, dtype=np.float32)
    for i in range(nfr):
        seg = sig[i * hop:i * hop + nfft]
        if len(seg) < nfft:
            seg = np.pad(seg, (0, nfft - len(seg)))
        sp = np.abs(np.fft.rfft(seg * win))[lo:hi]
        env[i] = sp.max()
    return env, sr / hop

def otsu(x):
    hist, edges = np.histogram(x, bins=256)
    c = (edges[:-1] + edges[1:]) / 2
    tot = hist.sum(); w0 = np.cumsum(hist).astype(float); m0 = np.cumsum(hist * c)
    mt = m0[-1]; w1 = tot - w0
    with np.errstate(divide='ignore', invalid='ignore'):
        v = (mt * w0 / tot - m0) ** 2 / (w0 * w1 / tot ** 2)
    return float(c[int(np.argmax(np.nan_to_num(v)))])

def runs(on):
    out = []; cur = bool(on[0]); ln = 1
    for v in on[1:]:
        v = bool(v)
        if v == cur: ln += 1
        else: out.append((cur, ln)); cur = v; ln = 1
    out.append((cur, ln))
    return out

def decode(R, fs, dot, tol=0.45):
    def near(x, ref):
        return abs(x - ref) <= ref * tol
    codes = []
    cur = ''
    for st, ln in R:
        d = ln / fs
        if st:
            if near(d, dot): cur += '.'
            elif near(d, dot * 3): cur += '-'
            else: cur += '#'          # unknown-length element
        else:
            if near(d, dot * 3):
                if cur: codes.append(cur); cur = ''
            elif d >= dot * 5:
                if cur: codes.append(cur); cur = ''
                codes.append('/')
            elif not near(d, dot):
                pass
    if cur: codes.append(cur)
    txt = ''
    for c in codes:
        if c == '/': txt += ' '
        else: txt += MORSE.get(c, '?')
    return txt, codes

if __name__ == '__main__':
    path = sys.argv[1]; f0 = float(sys.argv[2])
    bw = float(sys.argv[3]) if len(sys.argv) > 3 else 40.0
    a, sr = load(path)
    sig = a.mean(axis=1)
    env, fs = band_env(sig, sr, f0, bw)
    th = otsu(env)
    on = env > th
    R = runs(on)
    ons = np.array([l / fs for s, l in R if s])
    offs = np.array([l / fs for s, l in R if not s])
    print('f0=%.1f fs=%.0f frames=%d dur=%.1fs th=%.2f duty=%.3f maxenv=%.1f' % (f0, fs, len(env), len(env) / fs, th, on.mean(), env.max()))
    print('ON n=%d  min%.3f p25 %.3f med %.3f p75 %.3f max %.3f' % (len(ons), ons.min(), np.percentile(ons, 25), np.median(ons), np.percentile(ons, 75), ons.max()))
    print('OFF n=%d min%.3f p25 %.3f med %.3f p75 %.3f max %.3f' % (len(offs), offs.min(), np.percentile(offs, 25), np.median(offs), np.percentile(offs, 75), offs.max()))
    # histogram of quantized lengths (ms)
    for nm, arr in (('ON', ons), ('OFF', offs)):
        h, e = np.histogram(arr * 1000, bins=np.arange(0, 1200, 20))
        top = [(int((e[i] + e[i + 1]) / 2), int(h[i])) for i in np.argsort(-h)[:10] if h[i] > 0]
        print(nm, 'ms-hist:', top)
    # candidate dot = 25th pct of ON runs (shortest cluster)
    cands = sorted(set([round(float(x), 4) for x in np.percentile(ons, [10, 15, 20, 25, 30, 35, 40])]))
    best = []
    for dot in cands:
        txt, codes = decode(R, fs, dot)
        if not codes: continue
        good = sum(1 for c in txt if c.isalnum() or c == '_')
        bad = txt.count('?')
        best.append((good - bad, dot, txt))
    best.sort(reverse=True)
    print('--- dot candidates ---')
    for s, d, t in best[:6]:
        print('  dot=%.4fs  score=%d  %s' % (d, s, t[:200].replace('\n', ' ')))
