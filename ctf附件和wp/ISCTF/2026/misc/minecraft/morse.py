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
    '.-.-.-': '.', '--..--': ',', '..--..': '?', '-..-.': '/', '-....-': '-',
    '-.--.': '(', '-.--.-': ')', '.-..-.': '"', '...-..-': '$', '.--.-.': '@',
    '-...-': '=', '.-.-.': '+', '---...': ':', '-.-.-.': ';', '..--.-': '_',
}

def load(path):
    w = wave.open(path, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth(); sr = w.getframerate()
    raw = w.readframes(n); w.close()
    if sw == 2:
        a = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0
    elif sw == 4:
        a = np.frombuffer(raw, dtype='<i4').astype(np.float32) / 2147483648.0
    else:
        a = np.frombuffer(raw, dtype=np.uint8).astype(np.float32) / 128.0 - 1.0
    a = a.reshape(-1, ch)
    return a, sr

def analyze(sig, sr, name, fmin=150, fmax=5000, nfft=4096, hop=256):
    win = np.hanning(nfft).astype(np.float32)
    nfr = max(0, (len(sig) - nfft) // hop)
    if nfr < 10:
        print(name, 'too short'); return
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    lo = np.searchsorted(freqs, fmin); hi = np.searchsorted(freqs, fmax)
    E = np.empty((nfr, hi - lo), dtype=np.float32)
    for i in range(nfr):
        seg = sig[i * hop:i * hop + nfft] * win
        sp = np.abs(np.fft.rfft(seg))[lo:hi]
        E[i] = sp
    # on/off contrast for each bin: use ratio of high-percentile to low-percentile
    hiq = np.percentile(E, 90, axis=0)
    loq = np.percentile(E, 10, axis=0)
    score = (hiq - loq) / (np.median(E, axis=0) + 1e-9)
    best = int(np.argmax(score))
    frac_above = (E > (hiq[best] * 0.30)).mean(axis=0)
    cand = np.argsort(-score)[:10]
    print('==', name, 'frames', nfr, 'hop_ms', hop * 1000.0 / sr)
    for c in cand[:10]:
        print('   %.1f Hz score=%.2f hiq=%.1f loq=%.1f duty=%.3f' % (freqs[lo + c], score[c], hiq[c], loq[c], (E[:, c] > (hiq[c] * 0.3)).mean()))
    e = E[:, best]
    # Otsu threshold
    hist, edges = np.histogram(e, bins=256)
    centers = (edges[:-1] + edges[1:]) / 2
    tot = hist.sum(); w0 = np.cumsum(hist).astype(float)
    m0 = np.cumsum(hist * centers)
    mt = m0[-1]
    w1 = tot - w0
    with np.errstate(divide='ignore', invalid='ignore'):
        var = (mt * w0 / tot - m0) ** 2 / (w0 * w1 / tot ** 2)
    var = np.nan_to_num(var)
    th = centers[int(np.argmax(var))]
    on = e > th
    print('   best %.1f Hz th=%.2f duty=%.3f' % (freqs[lo + best], th, on.mean()))
    # run lengths
    runs = []
    cur = on[0]; ln = 1
    for v in on[1:]:
        if v == cur: ln += 1
        else: runs.append((cur, ln)); cur = v; ln = 1
    runs.append((cur, ln))
    ons = np.array([r[1] for r in runs if r[0]])
    offs = np.array([r[1] for r in runs if not r[0]])
    print('   on runs', len(ons), 'off runs', len(offs))
    for nm, arr in (('ON', ons), ('OFF', offs)):
        if len(arr):
            h = np.bincount(arr)
            top = np.argsort(-h)[:12]
            print('   %s hist:' % nm, [(int(t), int(h[t])) for t in top if h[t] > 0])
    return freqs, E, on, best, lo

def decode(on, dot, gap_char_mult=2.5, gap_word_mult=5.0):
    runs = []
    cur = on[0]; ln = 1
    for v in on[1:]:
        if v == cur: ln += 1
        else: runs.append((cur, ln)); cur = v; ln = 1
    runs.append((cur, ln))
    out = []
    sym = ''
    codes = []
    for st, ln in runs:
        if st:
            sym += '.' if ln < dot * 2 else '-'
        else:
            if ln >= dot * gap_word_mult:
                if sym: codes.append(sym); sym = ''
                codes.append('/')
            elif ln >= dot * gap_char_mult:
                if sym: codes.append(sym); sym = ''
    if sym: codes.append(sym)
    txt = ''
    for c in codes:
        if c == '/': txt += ' '
        else: txt += MORSE.get(c, '?')
    return txt, codes

if __name__ == '__main__':
    for path in sys.argv[1:]:
        a, sr = load(path)
        print('#### %s sr=%d ch=%d dur=%.1fs' % (path, sr, a.shape[1], len(a) / sr))
        chans = {'mix': a.mean(axis=1)} if a.shape[1] > 1 else {'mono': a[:, 0]}
        if a.shape[1] > 1:
            chans['L'] = a[:, 0]; chans['R'] = a[:, 1]
        for nm, s in chans.items():
            analyze(s, sr, nm)
