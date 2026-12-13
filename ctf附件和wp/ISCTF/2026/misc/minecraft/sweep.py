import sys, wave, numpy as np, base64, binascii, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

MORSE = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F',
    '--.': 'G', '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L',
    '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
    '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
    '-.--': 'Y', '--..': 'Z',
    '-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4',
    '.....': '5', '-....': '6', '--...': '7', '---..': '8', '----.': '9',
    '..--..': '?', '-..-.': '/', '-....-': '-', '.-.-.-': '.', '--..--': ',',
    '---...': ':', '-.-.-.': ';', '..--.-': '_', '.----.': "'", '.-..-.': '"',
    '.--.-.': '@', '-...-': '=', '.-.-.': '+', '-.--.': '(', '-.--.-': ')',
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

def stft_mag(sig, sr, nfft=4096, hop=None):
    hop = hop or int(sr * 0.004)
    win = np.hanning(nfft).astype(np.float32)
    nfr = max(0, (len(sig) - nfft) // hop + 1)
    M = np.empty((nfr, nfft // 2 + 1), dtype=np.float32)
    for i in range(nfr):
        M[i] = np.abs(np.fft.rfft(sig[i * hop:i * hop + nfft] * win))
    return M, sr / hop

def runs(on):
    out = []; cur = bool(on[0]); ln = 1
    for v in on[1:]:
        v = bool(v)
        if v == cur: ln += 1
        else: out.append((cur, ln)); cur = v; ln = 1
    out.append((cur, ln))
    return out

def decode(R, hop_s, dot, dash=2.4, tol=0.55):
    chars = []; cur = ''; out = ''
    for st, ln in R:
        d = ln * hop_s
        if st:
            if abs(d - dot) <= dot * tol: cur += '.'
            elif abs(d - dot * dash) <= dot * dash * tol: cur += '-'
        else:
            if dot * 1.8 <= d < dot * 4.2:
                if cur: chars.append(cur); cur = ''
            elif d >= dot * 4.2:
                if cur: chars.append(cur); cur = ''
                if chars and chars[-1] != '/': chars.append('/')
    if cur: chars.append(cur)
    for c in chars:
        out += ' ' if c == '/' else MORSE.get(c, '?')
    return out

def score_text(s):
    """higher is better: reward base32/flag-like text"""
    alnum = sum(1 for c in s if c.isalnum())
    s2 = s.replace(' ', '')
    best = alnum - 2 * s.count('?')
    up = ''.join(c for c in s if c.isalnum())
    for off in range(8):
        t = up[off:]
        for cut in range(len(t), 7, -1):
            try:
                b = base64.b32decode(t[:cut] + '=' * ((8 - cut % 8) % 8))
                if all(32 <= x < 127 or x in (9, 10, 13) for x in b) and len(b) > 6:
                    best += 1000 + len(b)
                    return best, b.decode('utf-8', 'replace')
            except Exception:
                continue
    return best, None

if __name__ == '__main__':
    path = sys.argv[1]
    lo = float(sys.argv[2]); hi = float(sys.argv[3]); step = float(sys.argv[4])
    bw = float(sys.argv[5]) if len(sys.argv) > 5 else 14.0
    a, sr = load(path)
    sig = a.mean(axis=1)
    M, fs = stft_mag(sig, sr)
    hop_s = 1.0 / fs
    freqs = np.fft.rfftfreq(4096, 1.0 / sr)
    print('frames', M.shape[0], 'hop_s %.4f' % hop_s)
    hits = []
    for f0 in np.arange(lo, hi, step):
        li = np.searchsorted(freqs, f0 - bw); hi_i = np.searchsorted(freqs, f0 + bw) + 1
        if li >= hi_i: continue
        env = M[:, li:hi_i].max(axis=1)
        th = float(np.percentile(env, 90))
        on = env > th
        if on.mean() < 0.003 or on.mean() > 0.6: continue
        R = runs(on)
        ons = np.array([l * hop_s for s, l in R if s])
        if len(ons) < 10: continue
        cands = set()
        for q in (5, 10, 15, 20, 25, 30, 40, 50):
            cands.add(round(float(np.percentile(ons, q)), 4))
        for dot in cands:
            if dot <= 0: continue
            txt = decode(R, hop_s, dot)
            sc, dec = score_text(txt)
            if dec is not None or sc > 40:
                hits.append((sc, f0, dot, txt[:100], dec))
    hits.sort(key=lambda x: -x[0])
    print('--- top hits ---')
    for sc, f0, dot, txt, dec in hits[:15]:
        print('f0=%.0f dot=%.4f sc=%d dec=%r :: %s' % (f0, dot, sc, dec, txt))
    print('total hits', len(hits))
