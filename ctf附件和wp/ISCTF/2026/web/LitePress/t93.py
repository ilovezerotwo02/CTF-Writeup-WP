# -*- coding: utf-8 -*-
"""t93: 抽取 globe.png / logo.png 里的 caBX (JUMBF/C2PA) chunk，解析 box 树，dump 所有字符串"""
import struct, zlib, re, json, os, hashlib

D = "assets"
TARGETS = ["globe.png", "logo.png"]

def chunks(b):
    off = 8
    while off + 8 <= len(b):
        ln = int.from_bytes(b[off:off+4], "big")
        ct = b[off+4:off+8]
        data = b[off+8:off+8+ln]
        yield ct, data, off
        if ct == b"IEND":
            break
        off += 12 + ln

def parse_boxes(b, depth=0, out=None, base=0):
    """JUMBF box: [4B len][4B type][payload]; superbox has 'jumd' child first"""
    if out is None: out = []
    off = 0
    while off + 8 <= len(b):
        ln = int.from_bytes(b[off:off+4], "big")
        typ = b[off+4:off+8]
        if ln < 8 or off + ln > len(b):
            out.append(("  "*depth + "RAW", base+off, b[off:off+200]))
            break
        payload = b[off+8:off+ln]
        try:
            t = typ.decode("ascii")
        except Exception:
            t = repr(typ)
        out.append(("  "*depth + t, base+off, payload))
        # 超级盒：类型以 jumb 开头，或 jumd 之后有子盒
        if typ in (b"jumb", b"jumdc2pa", b"jumdc2as", b"jumdchef"):
            parse_boxes(payload, depth+1, out, base+off+8)
        off += ln
    return out

STR = re.compile(rb"[\x20-\x7e\xc2-\xf4][\x20-\x7e\xc2-\xf4]{5,}")

for name in TARGETS:
    p = os.path.join(D, name)
    b = open(p, "rb").read()
    print("=" * 70)
    print(name, len(b), hashlib.md5(b).hexdigest())
    for ct, data, off in chunks(b):
        print("  chunk %-6s len=%-8d off=%d" % (ct.decode("latin1"), len(data), off))
        if ct == b"caBX":
            print("  --- caBX payload head:", data[:64].hex())
            print("  --- caBX ascii head:", data[:32])
            out = parse_boxes(data)
            for t, o, pl in out:
                print("    %-28s off=%-7d len=%-7d %s" % (t, o, len(pl), pl[:60].hex()))
            blob = data
            print("  --- strings in caBX ---")
            seen = set()
            for m in STR.finditer(blob):
                s = m.group(0)
                if s in seen: continue
                seen.add(s)
                try:
                    txt = s.decode("utf-8", "replace")
                except Exception:
                    continue
                print("    @%-7d %s" % (m.start(), txt[:200]))
            # 找 flag 形态
            for m in re.finditer(rb"[A-Za-z0-9_]{2,20}\{[^}]{0,120}\}", blob):
                print("    !! BRACE:", m.group(0))
            open(os.path.join(D, name + ".caBX.bin"), "wb").write(data)
            # 尝试解压（JUMBF 里可能有 zlib/deflate 段）
            for probe in (blob, blob[8:], blob[16:]):
                try:
                    z = zlib.decompress(probe)
                    print("    !! zlib inflate OK, %d -> %d bytes" % (len(probe), len(z)))
                    for m in STR.finditer(z):
                        print("       @%d %s" % (m.start(), m.group(0).decode("utf-8", "replace")[:200]))
                except Exception:
                    pass
