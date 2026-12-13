import sys, base64
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 原始摩斯分组（来自 verify.txt，去掉首尾伪影 E / H）
FULL = ['.', '/', '.', '/', '-.-', '-...', '--.-', '-..-', '.', '.....', '-...', '.-', '--.', '..', '.....',
        '-.-.', '.-', '...--', '...--', '---', '--.', '...-', '.--.', '..-', '-....', '...--', '...',
        '--...', '..', '--', '-.--', '--.', '..---', '....-', '-..', '--', '--', '...-', '..---', '--.',
        '...', '...--', '-', '....', '/', '....', '/']

MORSE = {}
for ch, code in [("A", ".-"), ("B", "-..."), ("C", "-.-."), ("D", "-.."), ("E", "."), ("F", "..-."),
                 ("G", "--."), ("H", "...."), ("I", ".."), ("J", ".---"), ("K", "-.-"), ("L", ".-.."),
                 ("M", "--"), ("N", "-."), ("O", "---"), ("P", ".--."), ("Q", "--.-"), ("R", ".-."),
                 ("S", "..."), ("T", "-"), ("U", "..-"), ("V", "...-"), ("W", ".--"), ("X", "-..-"),
                 ("Y", "-.--"), ("Z", "--.."),
                 ("0", "-----"), ("1", ".----"), ("2", "..---"), ("3", "...--"), ("4", "....-"),
                 ("5", "....."), ("6", "-...."), ("7", "--..."), ("8", "---.."), ("9", "----.")]:
    MORSE[code] = ch

def dec(groups):
    out = []
    for g in groups:
        if g == "/":
            out.append(" ")
        else:
            out.append(MORSE.get(g, "?"))
    return "".join(out)

variants = {}
variants["swap_dash_dot"] = [g if g == "/" else g.translate(str.maketrans(".-", "-.")) for g in FULL]
variants["reverse_order"] = FULL[::-1]
variants["reverse_each"] = [g if g == "/" else g[::-1] for g in FULL]
variants["orig"] = FULL

for name, gs in variants.items():
    s = dec(gs)
    print("==", name)
    print("   text:", s)
    core = s.replace(" ", "")
    for label, t in (("raw", core), ("upper", core.upper())):
        for pad in range(0, 8):
            try:
                r = base64.b32decode(t + "=" * pad, casefold=True)
                print("   b32 pad=%d -> %r" % (pad, r))
                break
            except Exception:
                continue
    print()
