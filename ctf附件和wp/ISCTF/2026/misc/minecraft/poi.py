import sys, os, zlib, struct
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\poi.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld\poi"

def chunks(path):
    data = open(path, "rb").read()
    out = []
    for i in range(1024):
        off = int.from_bytes(data[i*4:i*4+3], "big")
        cnt = data[i*4+3]
        if off == 0 or cnt == 0: continue
        start = off * 4096
        ln = struct.unpack(">I", data[start:start+4])[0]
        ctype = data[start+4]
        raw = data[start+5:start+5+ln-1]
        if ctype == 1: raw = __import__("gzip").decompress(raw)
        elif ctype == 2: raw = zlib.decompress(raw)
        out.append((i % 32, i // 32, raw, ctype))
    return out

def walk_strings(t, depth=0, path="$"):
    if isinstance(t, dict):
        for k, v in t.items():
            yield from walk_strings(v, depth+1, path + "." + str(k))
    elif isinstance(t, list):
        for i, v in enumerate(t):
            yield from walk_strings(v, depth+1, path + "[%d]" % i)
    elif isinstance(t, (bytes, bytearray)):
        try: s = t.decode("utf-8")
        except Exception: s = repr(t)
        yield path, s
    else:
        yield path, t

for fn in sorted(os.listdir(BASE)):
    p = os.path.join(BASE, fn)
    if not fn.endswith(".mca"): continue
    cs = chunks(p)
    P("\n### %s : %d chunks" % (fn, len(cs)))
    allstr = []
    types = {}
    for cx, cz, raw, ct in cs:
        try:
            r = nbt.Reader(raw)
            r.u8(); r.string()
            root = nbt.read_payload(r, 10)
        except Exception as e:
            P("   parse fail chunk(%d,%d): %s" % (cx, cz, e)); continue
        for path, val in walk_strings(root):
            if isinstance(val, str):
                allstr.append((cx, cz, path, val))
            elif isinstance(val, dict) and "type" in val:
                t = val.get("type")
                types[str(t)] = types.get(str(t), 0) + 1
    P("   strings: %d   sections/records: %d" % (len(allstr), sum(types.values())))
    P("   types: %s" % types)
    uniq = sorted(set(v for _, _, _, v in allstr))
    P("   unique string values (%d):" % len(uniq))
    for v in uniq[:120]:
        P("      %r" % v)
    # 扫关键词
    for kw in ("ISCTF", "flag", "ConGratu", "Your_Own", "on5_"):
        n = sum(1 for _, _, _, v in allstr if kw in v)
        P("   keyword %-10s -> %d" % (kw, n))

OUT.close()
print("done")
