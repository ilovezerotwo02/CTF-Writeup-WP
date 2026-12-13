import sys, os, zlib, re, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\slack2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); OUT.write(s + "\n")

DIM = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld"
KW = [b"ISCTF", b"flag", b"ConGratu", b"Your_Own", b"on5_", b"C0mpl", b"morse", b"base32", b"Part"]

def walk_strings(v, out, path=""):
    if isinstance(v, str):
        out.append((path, v))
    elif isinstance(v, dict):
        for k, vv in v.items():
            walk_strings(vv, out, path + "/" + str(k))
    elif isinstance(v, list):
        for i, vv in enumerate(v):
            walk_strings(vv, out, path + "[%d]" % i)

stats = collections.Counter()
allstreams = []

for sub in ("region", "entities", "poi"):
    d = os.path.join(DIM, sub)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        raw = open(os.path.join(d, fn), "rb").read()
        sectors = len(raw)//4096
        for i in range(1024):
            v = int.from_bytes(raw[i*4:i*4+4], "big")
            if v == 0: continue
            st, cnt = v >> 8, v & 0xFF
            if cnt == 0: continue
            blob = raw[st*4096:(st+cnt)*4096]
            ln = int.from_bytes(blob[0:4], "big"); ct = blob[4]
            # 1) 官方 payload 之后到扇区末
            tail = blob[5+ln:]
            if not any(tail): continue
            cx, cz = i % 32, i // 32
            tag = "%s/%s chunk(%d,%d) st=%d cnt=%d len=%d ct=%d" % (sub, fn, cx, cz, st, cnt, ln, ct)
            # 2) 在 tail 里找所有能成功 zlib/gzip 解压的位置
            found = 0
            for off in range(len(tail)):
                b = tail[off]
                if b != 0x78 and b != 0x1f and b != 0x08:
                    continue
                for wbits in (15, -15, 31):
                    try:
                        dec = zlib.decompressobj(wbits).decompress(tail[off:])
                    except Exception:
                        continue
                    if len(dec) < 40:
                        continue
                    found += 1
                    stats["streams"] += 1
                    kwh = [k.decode() for k in KW if k in dec]
                    P("\n[STREAM] %s  tailoff=%d wbits=%d -> %d B  kw=%r" % (tag, off, wbits, len(dec), kwh))
                    P("   head hex: %s" % dec[:48].hex())
                    try:
                        r = nbt.Reader(dec); t = r.u8(); nm = r.string()
                        root = nbt.read_payload(r, t)
                    except Exception as e:
                        asc = "".join(chr(c) if 32 <= c < 127 else "." for c in dec[:300])
                        P("   nbt fail (%s); ascii: %s" % (str(e)[:60], asc))
                        allstreams.append((tag, off, wbits, len(dec), None, dec))
                        break
                    ss = []
                    walk_strings(root, ss)
                    P("   NBT OK root=%r keys=%r" % (nm, sorted(root.keys()) if isinstance(root, dict) else type(root)))
                    P("   strings(%d): %r" % (len(ss), [s for _, s in ss][:80]))
                    allstreams.append((tag, off, wbits, len(dec), root, dec))
                    break
            if found == 0:
                stats["no-stream"] += 1
                P("\n[NOSTREAM] %s  tail=%d B nonzero=%d" % (tag, len(tail), sum(1 for c in tail if c)))
                P("   hex: %s" % tail[:64].hex())

P("\n\nSTATS: %r" % dict(stats))
OUT.close()
print("done")
