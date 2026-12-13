import sys, os, zlib, struct, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\allchunks_scan.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld"
DIRS = [("region", os.path.join(ROOT, "region")),
        ("entities", os.path.join(ROOT, "entities")),
        ("poi", os.path.join(ROOT, "poi"))]

NEEDLES = [b"ISCTF", b"ConGratu", b"Your_Own", b"on5_", b"C0mpl", b"Part", b"flag", b"ctf{"]

total_chunks = 0
ok_chunks = 0
fail = []

for tag, d in DIRS:
    if not os.path.isdir(d):
        P("!! missing dir %s" % d); continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        path = os.path.join(d, fn)
        data = open(path, "rb").read()
        P("\n=== %s/%s  %d bytes ===" % (tag, fn, len(data)))
        for idx in range(1024):
            off = idx * 4
            start = struct.unpack(">I", b"\x00" + data[off:off+3])[0]
            cnt = data[off+3]
            if start == 0 or cnt == 0: continue
            total_chunks += 1
            pos = start * 4096
            if pos + 5 > len(data):
                fail.append((tag, fn, idx, "oob")); continue
            length = struct.unpack(">I", data[pos:pos+4])[0]
            ctype = data[pos+4]
            raw = data[pos+5:pos+5+length]
            try:
                if ctype == 1:
                    dec = zlib.decompress(raw, 16 + zlib.MAX_WBITS)
                elif ctype == 2:
                    dec = zlib.decompress(raw)
                elif ctype == 3:
                    dec = raw
                else:
                    fail.append((tag, fn, idx, "ctype%d" % ctype)); continue
            except Exception as e:
                fail.append((tag, fn, idx, "zlib:%s" % e)); continue
            ok_chunks += 1
            # 在该 chunk 的解压字节里搜
            hits = []
            for nd in NEEDLES:
                for m in re.finditer(re.escape(nd), dec):
                    s = max(0, m.start() - 60); e = min(len(dec), m.end() + 120)
                    hits.append((nd.decode(), m.start(), dec[s:e]))
            if hits:
                cx = idx % 32; cz = idx // 32
                P("  >>> chunk idx=%d (local %d,%d) tag=%s len=%d hits=%d"
                  % (idx, cx, cz, tag, len(dec), len(hits)))
                for nd, off_, ctx in hits:
                    P("      [%s] @%d  %r" % (nd, off_, ctx))

P("\n\nTOTAL chunks=%d  decompressed_ok=%d  failed=%d" % (total_chunks, ok_chunks, len(fail)))
if fail:
    P("FAILURES (first 30):")
    for t, f, i, why in fail[:30]:
        P("   %s/%s idx=%d %s" % (t, f, i, why))
OUT.close()
