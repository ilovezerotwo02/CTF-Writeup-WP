import wave, numpy as np

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
SR = 8000

# ---------- C region morse ----------
lo, hi = int(17.9 * SR), int(25.7 * SR)
seg = a[lo:hi]
env = np.sqrt(np.convolve(seg * seg, np.ones(8) / 8, 'same'))
on = env > env.max() * 0.35

def morph(m, k):
    d = m.copy()
    for i in range(1, k):
        d[i:] |= m[:-i]; d[:-i] |= m[i:]
    e = d.copy()
    for i in range(1, k):
        e[i:] &= d[:-i]; e[:-i] &= d[i:]
    return e

on = morph(on, 12)
runs = []
cur = on[0]; n = 1
for v in on[1:]:
    if v == cur:
        n += 1
    else:
        runs.append((cur, n)); cur = v; n = 1
runs.append((cur, n))
if not runs[0][0]:
    runs = runs[1:]

ons = [n for v, n in runs if v]
DOT, DASH = min(ons), max(ons)
syms = []
for k, (v, n) in enumerate(runs):
    if v:
        s = "." if n < (DOT + DASH) / 2 else "-"
        g = runs[k + 1][1] if k + 1 < len(runs) else 0
        syms.append((s, g))

MORSE = {'.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F',
         '--.': 'G', '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L',
         '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
         '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
         '-.--': 'Y', '--..': 'Z', '-----': '0', '.----': '1', '..---': '2',
         '...--': '3', '....-': '4', '.....': '5', '-....': '6', '--...': '7',
         '---..': '8', '----.': '9'}

# gap thresholds: intra-letter ~650ms, inter-letter(word) ~1770ms
GL = 1200
txt = ""
cur = ""
for s, g in syms:
    cur += s
    if g >= GL:
        txt += MORSE.get(cur, "{%s}" % cur)
        cur = ""
if cur:
    txt += MORSE.get(cur, "{%s}" % cur)
print("C region morse -> %r" % txt)
print("symbols:", len(syms))

# ---------- D region DTMF ----------
ROWS = {697: '1', 770: '4', 852: '7', 941: '*'}
COLS = {1209: '1', 1336: '2', 1477: '3', 1633: 'A'}
KEY = {('1', '1'): '1', ('1', '2'): '2', ('1', '3'): '3',
       ('2', '1'): '4', ('2', '2'): '5', ('2', '3'): '6',
       ('3', '1'): '7', ('3', '2'): '8', ('3', '3'): '9',
       ('4', '2'): '0'}
ROWK = {697: '1', 770: '2', 852: '3', 941: '4'}
COLK = {1209: '1', 1336: '2', 1477: '3', 1633: '4'}

lo, hi = int(27.9 * SR), int(30.0 * SR)
seg = a[lo:hi]
env = np.sqrt(np.convolve(seg * seg, np.ones(16) / 16, 'same'))
on = env > env.max() * 0.3
on = morph(on, 10)
runs = []
cur = on[0]; n = 1
for v in on[1:]:
    if v == cur:
        n += 1
    else:
        runs.append((cur, n)); cur = v; n = 1
runs.append((cur, n))

digits = []
t = 0
for v, n in runs:
    if v and n > 20:
        s0 = lo + t
        chunk = a[s0:s0 + n]
        f = np.fft.rfftfreq(len(chunk), 1.0 / SR)
        m = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
        thr = m.max() * 0.35
        pk = []
        for i in range(1, len(m) - 1):
            if m[i] > thr and m[i] >= m[i - 1] and m[i] >= m[i + 1]:
                pk.append(f[i])
        pk.sort()
        # pick nearest row and col
        def near(table):
            best = None
            for tgt in table:
                d = min(abs(p - tgt) for p in pk) if pk else 999
                if best is None or d < best[1]:
                    best = (tgt, d)
            return best
        if len(pk) >= 2:
            r_ = near(ROWK); c_ = near(COLK)
            digits.append((round(r_[0]), round(c_[0]), KEY.get((ROWK[r_[0]], COLK[c_[0]]), '?')))
        else:
            digits.append(None)
    t += n

print("\nD region DTMF:")
for d in digits:
    print("   ", d)
print("digits ->", "".join(d[2] if d else "?" for d in digits))
