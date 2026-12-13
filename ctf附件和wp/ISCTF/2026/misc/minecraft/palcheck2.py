import sys, os, zlib, gzip, struct
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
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
        if ct == 1: raw = gzip.decompress(raw)
        elif ct == 2: raw = zlib.decompress(raw)
        out.append((i % 32, i // 32, raw))
    return out

seen = 0
for fn in sorted(os.listdir(BASE)):
    if not fn.endswith(".mca"): continue
    for cx, cz, raw in chunks(os.path.join(BASE, fn)):
        r = R(raw); r.u8(); r.s(); root = payload(r, 10)
        for sec in root.get("sections") or []:
            bs = sec.get("block_states")
            if not isinstance(bs, dict): continue
            for p in bs.get("palette") or []:
                if isinstance(p, dict):
                    print(fn, "chunk", cx, cz, "Y", sec.get("Y"), "| DICT PALETTE:", p)
                    seen += 1
                    if seen > 5: sys.exit()
print("dict palettes found:", seen)
