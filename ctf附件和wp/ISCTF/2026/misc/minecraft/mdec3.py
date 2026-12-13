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

def band_env(sig, sr, f0, bw=12.0, hop_s=0.004, nfft=8192):
    hop = max(1, int(round(sr * hop_s)))
    win = np.hanning(nfft).astype(np.float32)
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    lo = np.searchsorted(freqs, max(0, f0 - bw)); hi = np.searchsorted(freqs, f0 + bw) + 1
    nfr = max(0, (len(sig) - nfft) // hop + 1)
    env = np.empty(nfr, dtype=np.float32)
    for i in range(nfr):
        seg = sig[i * hop:i * hop + nfft]
        env[i] = np.abs(np.fft.rfft(seg * win))[lo:hi].max()
    return env, sr / hop, hop

def runs(on):
    out = []; cur = bool(on[0]); ln = 1
    for v in on[1:]:
        v = bool(v)
        if v == cur: ln += 1
        else: out.append((cur, ln)); cur = v; ln = 1
    out.append((cur, ln))
    return out

def decode(R, t0_hop_s, dot, dash_ratio=2.4, tol=0.55, word_gap=2.6):
    """ON length near dot -> '.', near dot*dash_ratio -> '-'.
       OFF near dot -> intra, near dot*3 -> char, near dot*7 -> word."""
    chars = []; cur = ''; out = ''
    for st, ln in R:
        d = ln * t0_hop_s
        if st:
            if abs(d - dot) <= dot * tol: cur += '.'
            elif abs(d - dot * dash_ratio) <= dot * dash_ratio * tol: cur += '-'
            else: cur += '#' if d > dot * 1.4 else '.'
        else:
            if d < dot * 1.8:
                pass
            elif d < dot * 4.2:
                if cur: chars.append(cur); cur = ''
            else:
                if cur: chars.append(cur); cur = ''
                if chars and chars[-1] != '/': chars.append('/')
    if cur: chars.append(cur)
    for c in chars:
        out += ' ' if c == '/' else MORSE.get(c, '?')
    return out, chars

if __name__ == '__main__':
    path = sys.argv[1]; f0 = float(sys.argv[2])
    th = float(sys.argv[3])
    bw = float(sys.argv[4]) if len(sys.argv) > 4 else 12.0
    a, sr = load(path)
    sig = a.mean(axis=1)
    env, fs, hop = band_env(sig, sr, f0, bw)
    hop_s = hop / sr
    on = env > th
    R = runs(on)
    ons = sorted(round(l * hop_s * 1000, 1) for s, l in R if s)
    offs = sorted(round(l * hop_s * 1000, 1) for s, l in R if not s)
    print('runs', len(R), 'hop_s', round(hop_s, 5))
    print('ON ms :', ons[:40], '...')
    print('OFF ms:', offs[:40], '...')
    for dot in (0.082, 0.08, 0.084, 0.075, 0.09, 0.045):
        txt, ch = decode(R, hop_s, dot)
        good = sum(1 for c in txt if c.isalnum() or c == '_')
        print('dot=%.3f -> good=%d bad=%d :: %s' % (dot, good, txt.count('?'), txt[:160]))
