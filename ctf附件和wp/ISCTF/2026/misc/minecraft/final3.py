import sys, base64, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\final3.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

MORSE = "KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH"

P("=== 1. base32 family attempts on the morse string ===")
def try_b32(s, tag, **kw):
    for pad in ("", "=", "==", "===", "====", "=====", "======"):
        try:
            d = base64.b32decode(s + pad, **kw)
            P("  %-22s pad=%-6r -> %r" % (tag, pad, d)); return d
        except Exception:
            pass
    P("  %-22s FAIL all paddings" % tag)
    return None

try_b32(MORSE, "forward")
try_b32(MORSE[::-1], "reversed")
try_b32(MORSE.swapcase(), "swapcase")
try_b32(MORSE, "casefold", casefold=True)
for alt in ("A-Z2-7", ):
    pass
# base32hex
try:
    import base64 as b
    P("  base32hex -> %r" % b.b32hexdecode(MORSE + "=" ))
except Exception as e:
    P("  base32hex fail %s" % e)
# base64 / base64url
for name, fn in (("b64", base64.b64decode), ("b64url", base64.urlsafe_b64decode)):
    for s in (MORSE, MORSE.lower(), MORSE[::-1]):
        try:
            P("  %-7s %-42s -> %r" % (name, s[:20]+"...", fn(s + "=" * (-len(s) % 4))))
        except Exception:
            pass

P("\n=== 2. end.txt section-sign lines: text length AFTER the colour code ===")
p = r"D:\桌面\笔记\src\isctf\misc\minecraft\end_poem.txt"
lines = open(p, encoding="utf-8").read().split("\n")
sec = []
for i, ln in enumerate(lines, 1):
    for m in re.finditer("\u00a7(.)", ln):
        sec.append((i, m.group(1), ln[m.end():]))
P("  count=%d" % len(sec))
codes = "".join(c for _, c, _ in sec)
P("  codes      = %s" % codes)
P("  hex->ascii = %r" % bytes.fromhex(codes).decode("utf-8", "replace"))
lens = [len(t) for _, _, t in sec]
P("  text lens  = %r" % lens)
P("  lens as chars (mod 95 +32) = %r" % "".join(chr(32 + (L % 95)) for L in lens))
P("  lens as chars (A1Z26 if 1..26) = %r" % "".join(chr(64 + L) if 1 <= L <= 26 else "?" for L in lens))
firsts = "".join(t[0] for _, _, t in sec if t)
P("  first chars after code = %r" % firsts)
P("  per line:")
for i, c, t in sec:
    P("    L%-4d \u00a7%s  len=%-3d %r" % (i, c, len(t), t))

P("\n=== 3. all § codes anywhere in the jar texts (sanity) ===")
import zipfile, os
jar = r"D:\桌面\笔记\src\isctf\misc\minecraft\versions\ISCTF\ISCTF.jar"
z = zipfile.ZipFile(jar)
for n in ("assets/minecraft/texts/end.txt", "assets/minecraft/texts/postcredits.txt", "assets/minecraft/texts/splashes.txt"):
    d = z.read(n).decode("utf-8", "replace")
    cs = re.findall("\u00a7(.)", d)
    P("  %-45s count=%d codes=%r" % (n, len(cs), "".join(cs)[:80]))
OUT.close()
