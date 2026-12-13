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

def het(sig, sr, f0, bw, out_fs=500.0):
    t = np.arange(len(sig), dtype=np.float64) / sr
    z = sig.astype(np.float64) * np.exp(-2j * np.pi * f0 * t)
    L = max(8, int(sr / (2 * bw)))
    k = np.ones(L) / L
    env = np.hypot(np.convolve(z.real, k, 'same'), np.convolve(z.imag, k, 'same'))
    step = max(1, int(round(sr / out_fs)))
    return env[::step].astype(np.float32), sr / step

def otsu(x):
    hist, edges = np.histogram(x, bins=256)
    c = (edges[:-1] + edges[1:]) / 2
    tot = hist.sum(); w0 = np.cumsum(hist).astype(float); m0 = np.cumsum(hist * c)
    mt = m0[-1]; w1 = tot - w0
    with np.errstate(divide='ignore', invalid='ignore'):
        v = (mt * w0 / tot - m0) ** 2 / (w0 * w1 / tot ** 2)
    return c[int(np.argmax(np.nan_to_num(v)))]

def runs(on):
    out = []; cur = bool(on[0]); ln = 1
    for v in on[1:]:
        v = bool(v)
        if v == cur: ln += 1
        else: out.append((cur, ln)); cur = v; ln = 1
    out.append((cur, ln))
    return out

def decode(R, dot, fs, char_mult=2.2, word_mult=5.0):
    syms = []; txt = ''; codes = []
    for st, ln in R:
        d = ln / fs
        if st:
            syms.append('.' if d < dot * char_mult else '-')
        else:
            if d >= dot * word_mult:
                if syms: codes.append(''.join(syms)); syms = []
                codes.append('/')
            elif d >= dot * char_mult:
                if syms: codes.append(''.join(syms)); syms = []
    if syms: codes.append(''.join(syms))
    for c in codes:
        txt += ' ' if c == '/' else MORSE.get(c, '?')
    return txt, codes

if __name__ == '__main__':
    path = sys.argv[1]
    f0 = float(sys.argv[2]) if len(sys.argv) > 2 else 2207.0
    bw = float(sys.argv[3]) if len(sys.argv) > 3 else 25.0
    a, sr = load(path)
    sig = a.mean(axis=1)
    env, fs = het(sig, sr, f0, bw)
    th = otsu(env)
    on = env > th
    R = runs(on)
    ons = np.array([l / fs for s, l in R if s])
    offs = np.array([l / fs for s, l in R if not s])
    print('fs=%.1f frames=%d th=%.4f duty=%.3f' % (fs, len(env), th, on.mean()))
    print('ON secs: min%.3f p10 %.3f med %.3f p90 %.3f max %.3f' % (ons.min(), np.percentile(ons, 10), np.median(ons), np.percentile(ons, 90), ons.max()))
    print('OFF secs: min%.3f p10 %.3f med %.3f p90 %.3f max %.3f' % (offs.min(), np.percentile(offs, 10), np.median(offs), np.percentile(offs, 90), offs.max()))
    # try many dot lengths, score by decodable ratio
    best = []
    for dot in np.arange(0.02, 0.61, 0.005):
        txt, codes = decode(R, float(dot), fs)
        if not codes: continue
        bad = txt.count('?'); good = len([c for c in txt if c.isalnum() or c in '_'])
        if good == 0: continue
        score = good / (bad + 1)
        best.append((score, float(dot), len(codes), txt[:120]))
    best.sort(reverse=True)
    print('--- top dot hypotheses ---')
    for s, d, n, t in best[:8]:
        print('  dot=%.3fs codes=%d score=%.1f | %s' % (d, n, s, t))
    d0 = best[0][1] if best else 0.1
    txt, codes = decode(R, d0, fs)
    print('--- full decode dot=%.3f ---' % d0)
    print(txt)
    print('codes:', codes[:80])
