import sys, os, zlib, gzip, re, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\filtered_scan.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

P("=" * 70)
P("A. player .dat 原始解压字节里找 filtered / hover / click / extra")
p = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\players\data\a01e3843-e521-3998-958a-f459800e4d11.dat"
raw = open(p, "rb").read()
try:
    dec = gzip.decompress(raw)
except Exception as e:
    dec = zlib.decompress(raw)
P("  decompressed %d bytes (raw %d)" % (len(dec), len(raw)))
for kw in (b"filtered", b"hover", b"click", b"insertion", b"extra", b"interpret",
           b"written_book_content", b"pages", b"raw", b"title", b"author",
           b"generation", b"resolved"):
    idxs = [m.start() for m in re.finditer(re.escape(kw), dec)]
    P("  %-24s count=%d  offs=%r" % (kw.decode(), len(idxs), idxs[:8]))

P("\n  --- 全量 printable 串 (len>=3) ---")
strs = re.findall(rb"[\x20-\x7e]{3,}", dec)
for s in strs:
    P("    %r" % s)

P("\n  --- 所有非 ASCII 段 (UTF-8 解码) ---")
for m in re.finditer(rb"(?:[\xe0-\xef][\x80-\xbf]{2}|[\x20-\x7e]){4,}", dec):
    try:
        t = m.group().decode("utf-8")
    except Exception:
        continue
    if any(ord(c) > 127 for c in t):
        P("    @%d %r" % (m.start(), t))

P("\n" + "=" * 70)
P("B. 全部 chunk 解压字节里找 filtered（含 command_block / sign / book）")
ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld"
import struct
hits = 0
for tag in ("region", "entities", "poi"):
    d = os.path.join(ROOT, tag)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        data = open(os.path.join(d, fn), "rb").read()
        for idx in range(1024):
            off = idx * 4
            start = struct.unpack(">I", b"\x00" + data[off:off+3])[0]
            cnt = data[off+3]
            if start == 0 or cnt == 0: continue
            pos = start * 4096
            if pos + 5 > len(data): continue
            length = struct.unpack(">I", data[pos:pos+4])[0]
            ctype = data[pos+4]
            rawc = data[pos+5:pos+5+length]
            try:
                decc = zlib.decompress(rawc, 16+zlib.MAX_WBITS) if ctype == 1 else zlib.decompress(rawc)
            except Exception:
                continue
            for kw in (b"filtered", b"hover_event", b"click_event", b"clickEvent",
                       b"hoverEvent", b"insertion"):
                for m in re.finditer(re.escape(kw), decc):
                    hits += 1
                    s = max(0, m.start()-100); e = min(len(decc), m.end()+200)
                    P("  HIT %s/%s idx=%d %s @%d" % (tag, fn, idx, kw.decode(), m.start()))
                    P("      %r" % decc[s:e])
P("  total hits: %d" % hits)
OUT.close()
