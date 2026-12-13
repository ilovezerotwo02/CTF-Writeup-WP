import sys, os, zlib, struct, gzip
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\blocks.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld\region"

class R:
    def __init__(self, d): self.d = d; self.i = 0
    def u8(self):
        v = self.d[self.i]; self.i += 1; return v
    def i8(self):
        v = struct.unpack(">b", self.d[self.i:self.i+1])[0]; self.i += 1; return v
    def i16(self):
        v = struct.unpack(">h", self.d[self.i:self.i+2])[0]; self.i += 2; return v
    def u16(self):
        v = struct.unpack(">H", self.d[self.i:self.i+2])[0]; self.i += 2; return v
    def i32(self):
        v = struct.unpack(">i", self.d[self.i:self.i+4])[0]; self.i += 4; return v
    def i64(self):
        v = struct.unpack(">q", self.d[self.i:self.i+8])[0]; self.i += 8; return v
    def f32(self):
        v = struct.unpack(">f", self.d[self.i:self.i+4])[0]; self.i += 4; return v
    def f64(self):
        v = struct.unpack(">d", self.d[self.i:self.i+8])[0]; self.i += 8; return v
    def s(self):
        n = self.u16(); b = self.d[self.i:self.i+n]; self.i += n
        try: return b.decode("utf-8")
        except Exception: return b.decode("gbk", "replace")
    def raw(self, n):
        b = self.d[self.i:self.i+n]; self.i += n; return bytes(b)

def payload(r, t):
    if t == 1: return r.i8()
    if t == 2: return r.i16()
    if t == 3: return r.i32()
    if t == 4: return r.i64()
    if t == 5: return r.f32()
    if t == 6: return r.f64()
    if t == 7:
        n = r.i32(); return r.raw(n)
    if t == 8: return r.s()
    if t == 9:
        et = r.u8(); n = r.i32()
        return [payload(r, et) for _ in range(n)]
    if t == 10:
        d = {}
        while True:
            tt = r.u8()
            if tt == 0: break
            nm = r.s(); d[nm] = payload(r, tt)
        return d
    if t == 11:
        n = r.i32(); return [r.i32() for _ in range(n)]
    if t == 12:
        n = r.i32(); return [r.i64() for _ in range(n)]
    raise ValueError("tag %d" % t)

def chunks(path):
    data = open(path, "rb").read(); out = []
    for i in range(1024):
        off = int.from_bytes(data[i*4:i*4+3], "big"); cnt = data[i*4+3]
        if off == 0 or cnt == 0: continue
        st = off*4096
        ln = struct.unpack(">I", data[st:st+4])[0]; ct = data[st+4]
        raw = data[st+5:st+5+ln-1]
        try:
            if ct == 1: raw = gzip.decompress(raw)
            elif ct == 2: raw = zlib.decompress(raw)
        except Exception as e:
            continue
        out.append((i % 32, i // 32, raw))
    return out

def expand(names, longs, bits):
    """1.16+ 非跨 long 边界打包"""
    n = len(names)
    if n <= 1:
        return [0]*4096
    vals = []
    per = 64 // bits
    mask = (1 << bits) - 1
    for v in longs:
        u = v & 0xFFFFFFFFFFFFFFFF
        for k in range(per):
            if len(vals) >= 4096: break
            vals.append((u >> (k*bits)) & mask)
        if len(vals) >= 4096: break
    while len(vals) < 4096: vals.append(0)
    return vals[:4096]

hist = Counter()
pos_by_block = defaultdict(list)
parse_fail = 0
palstr = 0

for fn in sorted(os.listdir(BASE)):
    if not fn.endswith(".mca"): continue
    for cx, cz, raw in chunks(os.path.join(BASE, fn)):
        try:
            r = R(raw); r.u8(); r.s()
            root = payload(r, 10)
        except Exception as e:
            parse_fail += 1; continue
        secs = root.get("sections") or []
        for sec in secs:
            if not isinstance(sec, dict): continue
            bs = sec.get("block_states")
            if not isinstance(bs, dict): continue
            pal = bs.get("palette") or []
            names = []
            for p in pal:
                if isinstance(p, dict):
                    nm = p.get("Name", "?")
                else:
                    nm = p; palstr += 1
                names.append(str(nm))
            if not names: continue
            dat = bs.get("data")
            y0 = sec.get("Y", 0)
            if not dat:
                grid = [0]*4096
            else:
                bits = max(4, (len(names)-1).bit_length())
                grid = expand(names, dat, bits)
            for idx, pi in enumerate(grid):
                if pi >= len(names): continue
                nm = names[pi]
                hist[nm] += 1
                if nm not in ("minecraft:air", "minecraft:cave_air", "minecraft:void_air"):
                    ly = idx >> 8; lz = (idx >> 4) & 15; lx = idx & 15
                    pos_by_block[nm].append((cx*16+lx, y0*16+ly, cz*16+lz))

P("parse fail chunks:", parse_fail, "palette-string entries:", palstr)
P("distinct block types:", len(hist))
air = hist.get("minecraft:air",0)+hist.get("minecraft:cave_air",0)+hist.get("minecraft:void_air",0)
P("total solid blocks:", sum(hist.values()) - air)
P("\n=== full histogram ===")
for nm, c in hist.most_common():
    P("  %-58s %8d" % (nm, c))

P("\n=== RARE blocks (<300) with coords ===")
for nm, c in sorted(hist.items(), key=lambda x: x[1]):
    if c < 300 and not nm.endswith("air"):
        P("\n  %s  x%d" % (nm, c))
        for p in sorted(pos_by_block[nm])[:200]:
            P("      %s" % (p,))
OUT.close()
print("done")
