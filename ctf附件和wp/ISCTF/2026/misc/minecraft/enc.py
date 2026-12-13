import sys, os, re, json, base64, binascii
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt, scan_region

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\enc.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
DIM = os.path.join(SAVE, "dimensions", "minecraft", "overworld")

def collect_strings(v, out):
    if isinstance(v, str):
        out.append(v)
    elif isinstance(v, dict):
        for k, vv in v.items():
            out.append(k); collect_strings(vv, out)
    elif isinstance(v, list):
        for vv in v:
            collect_strings(vv, out)

allstr = []
for sub in ("region", "entities", "poi"):
    d = os.path.join(DIM, sub)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        for cx, cz, raw in scan_region.chunks(os.path.join(d, fn)):
            if raw is None: continue
            try: root = scan_region.nbt_reader_from_raw(raw)
            except Exception: continue
            collect_strings(root, allstr)
for root2, dirs, fs in os.walk(SAVE):
    for f in fs:
        if f.endswith(".dat"):
            try: collect_strings(nbt.load(os.path.join(root2, f)), allstr)
            except Exception: pass

P("total strings collected:", len(allstr))
uniq = sorted(set(allstr))
P("unique:", len(uniq))

B32 = re.compile(r"^[A-Z2-7]{16,}$")
B64 = re.compile(r"^[A-Za-z0-9+/]{20,}={0,2}$")
HEX = re.compile(r"^[0-9a-fA-F]{16,}$")
BIN = re.compile(r"^[01]{24,}$")

def try_dec(s):
    res = []
    if B32.match(s):
        t = s + "=" * ((8 - len(s) % 8) % 8)
        try:
            d = base64.b32decode(t)
            res.append(("b32", d))
        except Exception as e:
            res.append(("b32fail", str(e)))
    if HEX.match(s) and len(s) % 2 == 0:
        try: res.append(("hex", bytes.fromhex(s)))
        except Exception: pass
    if B64.match(s):
        try:
            d = base64.b64decode(s + "=" * ((4 - len(s) % 4) % 4))
            res.append(("b64", d))
        except Exception: pass
    return res

P("\n=== strings matching base32/base64/hex/bin patterns (len>=16) ===")
n = 0
for s in uniq:
    if len(s) < 16: continue
    if not (B32.match(s) or (HEX.match(s) and len(s) % 2 == 0) or BIN.match(s) or (B64.match(s) and len(s) >= 20)):
        continue
    n += 1
    P("\n  RAW %r (len %d)" % (s, len(s)))
    for kind, d in try_dec(s):
        if isinstance(d, bytes):
            printable = sum(32 <= c < 127 for c in d) / max(1, len(d))
            P("     %-4s -> %r  printable=%.2f" % (kind, d[:80], printable))
        else:
            P("     %-8s %s" % (kind, d))
P("pattern hits:", n)

# 也扫所有含 { 或 } 的字符串
P("\n=== strings containing braces ===")
for s in uniq:
    if "{" in s or "}" in s:
        P("  %r" % s)

# 检查 written_book 的每一页是否有零宽/不可见字符
P("\n=== written_book page raw codepoints (non-CJK ones) ===")
pl = nbt.load(os.path.join(SAVE, "players", "data", "a01e3843-e521-3998-958a-f459800e4d11.dat"))
def find_book(v):
    if isinstance(v, dict):
        for k, vv in v.items():
            if "written_book_content" in str(k):
                yield vv
            yield from find_book(vv)
    elif isinstance(v, list):
        for vv in v:
            yield from find_book(vv)
for b in find_book(pl):
    pages = b.get("pages", [])
    for i, pg in enumerate(pages):
        raw = pg.get("raw", "") if isinstance(pg, dict) else str(pg)
        odd = [(j, ch, hex(ord(ch))) for j, ch in enumerate(raw) if not ("\u4e00" <= ch <= "\u9fff") and not ch.isascii()]
        P("  page%d len=%d nonCJK-nonASCII=%r" % (i, len(raw), odd))
        P("        repr=%r" % raw)

OUT.close()
