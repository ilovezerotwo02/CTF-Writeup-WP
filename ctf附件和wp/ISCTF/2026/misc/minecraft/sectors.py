import sys, os, zlib, gzip, io, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\sectors.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
DIM = os.path.join(SAVE, "dimensions", "minecraft", "overworld")

def analyze(path, label):
    raw = open(path, "rb").read()
    size = len(raw)
    sectors = size // 4096
    assert size % 4096 == 0, "size not multiple of 4096: %d" % size
    P("\n===== %s  (%d B = %d sectors) =====" % (label, size, sectors))

    used = [False] * sectors
    ctypes = collections.Counter()
    entries = []
    for i in range(1024):
        off = i * 4
        v = int.from_bytes(raw[off:off+4], "big")
        if v == 0:
            continue
        start = v >> 8
        cnt = v & 0xFF
        if cnt == 0:
            continue
        cx, cz = i % 32, i // 32
        ctype = raw[start*4096 + 4] if start*4096+4 < size else -1
        ctypes[ctype] += 1
        entries.append((cx, cz, start, cnt, ctype))
        for s in range(start, min(start+cnt, sectors)):
            used[s] = True
    P("chunks present: %d  ctype distribution: %r" % (len(entries), dict(ctypes)))
    for s in range(0, 2):
        used[s] = True   # header sectors

    # 未引用扇区
    free = [i for i in range(sectors) if not used[i]]
    P("unreferenced sectors: %d / %d  (%.1f%%)" % (len(free), sectors, 100.0*len(free)/sectors))

    # 把连续的空洞合并成段
    holes = []
    if free:
        st = free[0]; prev = free[0]
        for s in free[1:]:
            if s == prev + 1:
                prev = s
            else:
                holes.append((st, prev)); st = s; prev = s
        holes.append((st, prev))
    P("hole runs: %d" % len(holes))

    # 逐空洞检查内容是否全零
    nonzero_holes = []
    for a, b in holes:
        blob = raw[a*4096:(b+1)*4096]
        if any(blob):
            nz = sum(1 for c in blob if c)
            nonzero_holes.append((a, b, nz, blob))
    P("holes containing NON-ZERO bytes: %d" % len(nonzero_holes))
    for a, b, nz, blob in nonzero_holes:
        P("  hole sectors %d..%d  (%d B)  nonzero bytes=%d" % (a, b, len(blob), nz))
        # 打印非零片段
        nz_pos = [i for i, c in enumerate(blob) if c]
        P("     first nonzero at byte %d, last at %d" % (nz_pos[0], nz_pos[-1]))
        P("     head hex: %s" % blob[:64].hex())
        P("     ascii   : %r" % blob[:120])
        # 尝试 zlib/gzip 解压
        for name, fn in (("zlib", lambda d: zlib.decompress(d)),
                         ("gzip", lambda d: gzip.decompress(d)),
                         ("raw-deflate", lambda d: zlib.decompressobj(-15).decompress(d))):
            try:
                d = fn(blob)
                P("     %s OK -> %d B, head=%r" % (name, len(d), d[:100]))
            except Exception as e:
                P("     %s fail: %s" % (name, e))
    return entries, used, sectors, raw

for sub, pat in (("region", ".mca"), ("entities", ".mca"), ("poi", ".mca")):
    d = os.path.join(DIM, sub)
    if not os.path.isdir(d):
        continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(pat):
            continue
        analyze(os.path.join(d, fn), "%s/%s" % (sub, fn))

OUT.close()
