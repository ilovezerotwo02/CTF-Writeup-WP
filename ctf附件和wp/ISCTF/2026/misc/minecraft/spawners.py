import sys, os, zlib, struct
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\spawners.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld\region"

def chunks(path):
    data = open(path, "rb").read()
    out = []
    for i in range(1024):
        off = int.from_bytes(data[i*4:i*4+3], "big"); cnt = data[i*4+3]
        if off == 0 or cnt == 0: continue
        start = off * 4096
        ln = struct.unpack(">I", data[start:start+4])[0]
        ctype = data[start+4]
        raw = data[start+5:start+5+ln-1]
        if ctype == 1: raw = __import__("gzip").decompress(raw)
        elif ctype == 2: raw = zlib.decompress(raw)
        out.append((i % 32, i // 32, raw))
    return out

def find_be(t, out):
    if isinstance(t, dict):
        i = t.get("id")
        if isinstance(i, (bytes, bytearray)) or isinstance(i, str):
            s = i.decode() if isinstance(i, (bytes, bytearray)) else i
            if s in ("minecraft:mob_spawner", "minecraft:trial_spawner", "minecraft:vault",
                     "minecraft:lectern", "minecraft:jukebox", "minecraft:beehive"):
                out.append(t)
        for v in t.values(): find_be(v, out)
    elif isinstance(t, list):
        for v in t: find_be(v, out)

interesting = []
for fn in sorted(os.listdir(BASE)):
    if not fn.endswith(".mca"): continue
    for cx, cz, raw in chunks(os.path.join(BASE, fn)):
        try:
            r = nbt.Reader(raw); r.u8(); r.string()
            root = nbt.read_payload(r, 10)
        except Exception: continue
        res = []
        find_be(root, res)
        for be in res:
            bid = be.get("id")
            bid = bid.decode() if isinstance(bid, (bytes, bytearray)) else str(bid)
            interesting.append((fn, cx, cz, bid, be))

P("total interesting BEs:", len(interesting))
from collections import Counter
P(Counter(b for _, _, _, b, _ in interesting))

def show(v, indent=0, maxd=6):
    sp = "  " * indent
    if isinstance(v, dict):
        for k, vv in v.items():
            kk = k.decode() if isinstance(k, (bytes, bytearray)) else str(k)
            if isinstance(vv, (dict, list)):
                P(sp + kk + ":")
                show(vv, indent+1, maxd)
            else:
                if isinstance(vv, (bytes, bytearray)):
                    try: vv = vv.decode("utf-8")
                    except Exception: vv = repr(vv)
                P("%s%s = %r" % (sp, kk, vv))
    elif isinstance(v, list):
        for idx, vv in enumerate(v):
            if isinstance(vv, (dict, list)):
                P(sp + "[%d]:" % idx); show(vv, indent+1, maxd)
            else:
                if isinstance(vv, (bytes, bytearray)):
                    try: vv = vv.decode("utf-8")
                    except Exception: vv = repr(vv)
                P("%s[%d] = %r" % (sp, idx, vv))

for fn, cx, cz, bid, be in interesting:
    P("\n" + "="*70)
    P("%s chunk(%d,%d) %s" % (fn, cx, cz, bid))
    show(be, 0)

OUT.close()
print("done")
