import sys, os, zlib, struct, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\threes.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld"
P("找 chunk 内所有连续 >=8 个相同字符或 >=8 位数字的串")
hits = {}
for tag in ("region", "entities", "poi"):
    d = os.path.join(ROOT, tag)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        data = open(os.path.join(d, fn), "rb").read()
        for idx in range(1024):
            off = idx*4
            start = struct.unpack(">I", b"\x00"+data[off:off+3])[0]; cnt = data[off+3]
            if not start or not cnt: continue
            pos = start*4096
            if pos+5 > len(data): continue
            ln = struct.unpack(">I", data[pos:pos+4])[0]; ct = data[pos+4]
            raw = data[pos+5:pos+5+ln]
            try:
                dec = zlib.decompress(raw, 16+zlib.MAX_WBITS) if ct == 1 else zlib.decompress(raw)
            except Exception:
                continue
            for m in re.finditer(rb"([0-9A-Za-z_:\-])\1{7,}", dec):
                s = m.group(0)
                if len(s) >= 8:
                    key = (tag, fn, idx, s[:48])
                    hits.setdefault(key, []).append(m.start())
            for m in re.finditer(rb"[0-9]{8,}", dec):
                s = m.group(0)
                key = (tag, fn, idx, s[:48])
                hits.setdefault(key, []).append(m.start())

P("distinct repeated/numeric runs: %d" % len(hits))
for k in sorted(hits, key=lambda x: -len(hits[x]))[:60]:
    tag, fn, idx, s = k
    P("  %s/%s idx=%-5d n=%-3d %r" % (tag, fn, idx, len(hits[k]), s))

# dump raw context of the "333..." ones
P("\n=== 333 串的上下文 ===")
for k in hits:
    tag, fn, idx, s = k
    if b"3333" not in s: continue
    d = os.path.join(ROOT, tag)
    data = open(os.path.join(d, fn), "rb").read()
    off = idx*4
    start = struct.unpack(">I", b"\x00"+data[off:off+3])[0]; cnt = data[off+3]
    pos = start*4096
    ln = struct.unpack(">I", data[pos:pos+4])[0]; ct = data[pos+4]
    raw = data[pos+5:pos+5+ln]
    dec = zlib.decompress(raw, 16+zlib.MAX_WBITS) if ct == 1 else zlib.decompress(raw)
    for o in hits[k][:3]:
        P("  %s/%s idx=%d @%d:" % (tag, fn, idx, o))
        P("    %r" % dec[max(0, o-120):o+200])
OUT.close()
