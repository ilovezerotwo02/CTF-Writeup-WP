import wave, numpy as np

P = r'D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav'
w = wave.open(P, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
SR = 8000

lo, hi = int(17.9 * SR), int(25.7 * SR)
seg = a[lo:hi]
hop = 8          # 1ms
env = np.sqrt(np.convolve(seg * seg, np.ones(hop) / hop, 'same'))
thr = env.max() * 0.35
on = env > thr

runs = []
cur = on[0]; n = 1
for v in on[1:]:
    if v == cur:
        n += 1
    else:
        runs.append((cur, n)); cur = v; n = 1
runs.append((cur, n))
# merge tiny glitches
merged = []
for v, n in runs:
    if n <= 2 and merged and merged[-1][0] == v:
        merged[-1] = (v, merged[-1][1] + n)
    elif n <= 2:
        if merged:
            merged[-1] = (merged[-1][0], merged[-1][1] + n)
        else:
            merged.append((v, n))
    else:
        merged.append((v, n))
runs = merged

ons = [n for v, n in runs if v]
offs = [n for v, n in runs if not v]
print("on ms:", sorted({round(n / SR * 1000) for n in ons}))
print("off ms:", sorted({round(n / SR * 1000) for n in offs}))

DOT = min(ons)
DASH = max(ons)
print("DOT=%dms DASH=%dms ratio %.2f" % (DOT * 1000 // SR, DASH * 1000 // SR, DASH / DOT))

# build morse text
out = []
cur = ""
for v, n in runs:
    if v:
        cur += "." if n < (DOT + DASH) / 2 else "-"
    else:
        if cur:
            out.append(cur); cur = ""
            # decide letter vs word gap
            pass
# need gap info: redo pairing
seq = []
i = 0
while i < len(runs):
    if runs[i][0]:
        sym = "." if runs[i][1] < (DOT + DASH) / 2 else "-"
        gap = runs[i + 1][1] if i + 1 < len(runs) else 0
        seq.append((sym, gap))
        i += 2
    else:
        seq.append((None, runs[i][1]))
        i += 1

MORSE = {'.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F',
         '--.': 'G', '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L',
         '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
         '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
         '-.--': 'Y', '--..': 'Z', '-----': '0', '.----': '1', '..---': '2',
         '...--': '3', '....-': '4', '.....': '5', '-....': '6', '--...': '7',
         '---..': '8', '----.': '9'}

letters = []
cur = ""
for sym, gap in seq:
    if sym is None:
        continue
    cur += sym
    g = gap / SR * 1000
    if g > 250:          # word gap
        if cur:
            letters.append(cur); cur = ""
        letters.append(" ")
    elif g > 130:        # letter gap
        if cur:
            letters.append(cur); cur = ""
if cur:
    letters.append(cur)

txt = "".join(MORSE.get(l, "[%s]" % l) if l != " " else " " for l in letters)
print("\nletters:", letters)
print("decoded :", txt)
