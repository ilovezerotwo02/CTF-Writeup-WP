import wave, numpy as np

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
SR = 8000

lo, hi = int(17.9 * SR), int(25.7 * SR)
seg = a[lo:hi]
env = np.sqrt(np.convolve(seg * seg, np.ones(8) / 8, 'same'))
on = env > env.max() * 0.35

# close gaps shorter than 8 samples (1ms) and drop blips shorter than 8
def morph(mask, k):
    out = mask.copy()
    # dilate
    d = out.copy()
    for i in range(1, k):
        d[i:] |= out[:-i]
        d[:-i] |= out[i:]
    e = d.copy()
    for i in range(1, k):
        e[i:] &= d[:-i]
        e[:-i] &= d[i:]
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

ons = [n for v, n in runs if v]
offs = [n for v, n in runs if not v]
print("on ms :", sorted({round(n / SR * 1000) for n in ons}))
print("off ms:", sorted({round(n / SR * 1000) for n in offs}))
print("count on:", len(ons))

DOT = min(ons); DASH = max(ons)
print("DOT=%d DASH=%d ratio %.2f" % (DOT, DASH, DASH / DOT))

MORSE = {'.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F',
         '--.': 'G', '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L',
         '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
         '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
         '-.--': 'Y', '--..': 'Z', '-----': '0', '.----': '1', '..---': '2',
         '...--': '3', '....-': '4', '.....': '5', '-....': '6', '--...': '7',
         '---..': '8', '----.': '9', '.-.-.-': '.', '--..--': ',', '..--..': '?',
         '-.-.--': '!', '-..-.': '/', '-....-': '-', '-.--.': '(', '-.--.-': ')',
         '.-..-.': '"', '...-..-': '$', '.-...': '&', '.----.': "'", '---...': ':',
         '-.-.-.': ';', '-...-': '=', '.-.-.': '+', '..--.-': '_', '.-..-.': '"',
         '...---...': 'SOS'}

letters = []
cur = ""
for k, (v, n) in enumerate(runs):
    if v:
        cur += "." if n < (DOT + DASH) / 2 else "-"
    else:
        if cur:
            letters.append(cur); cur = ""
# split on gaps: need to know which off runs separate letters
# rebuild with gaps
cur = ""
res = []
for k, (v, n) in enumerate(runs):
    if v:
        cur += "." if n < (DOT + DASH) / 2 else "-"
    else:
        if cur:
            res.append((cur, n))
            cur = ""
if cur:
    res.append((cur, 0))

print("\n--- symbols & gaps ---")
for s, g in res:
    print("%-8s gap %dms  -> %s" % (s, g, MORSE.get(s, "?")))
