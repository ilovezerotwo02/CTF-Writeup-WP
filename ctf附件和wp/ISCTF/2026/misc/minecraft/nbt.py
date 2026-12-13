import gzip, struct, sys

TAG_END=0;TAG_BYTE=1;TAG_SHORT=2;TAG_INT=3;TAG_LONG=4;TAG_FLOAT=5;TAG_DOUBLE=6
TAG_BYTE_ARRAY=7;TAG_STRING=8;TAG_LIST=9;TAG_COMPOUND=10;TAG_INT_ARRAY=11;TAG_LONG_ARRAY=12


class Reader:
    def __init__(self, data):
        self.d = data; self.p = 0
    def u8(self):
        v = self.d[self.p]; self.p += 1; return v
    def i8(self):
        v = struct.unpack_from('>b', self.d, self.p)[0]; self.p += 1; return v
    def i16(self):
        v = struct.unpack_from('>h', self.d, self.p)[0]; self.p += 2; return v
    def u16(self):
        v = struct.unpack_from('>H', self.d, self.p)[0]; self.p += 2; return v
    def i32(self):
        v = struct.unpack_from('>i', self.d, self.p)[0]; self.p += 4; return v
    def i64(self):
        v = struct.unpack_from('>q', self.d, self.p)[0]; self.p += 8; return v
    def f32(self):
        v = struct.unpack_from('>f', self.d, self.p)[0]; self.p += 4; return v
    def f64(self):
        v = struct.unpack_from('>d', self.d, self.p)[0]; self.p += 8; return v
    def raw(self, n):
        v = self.d[self.p:self.p+n]; self.p += n; return v
    def string(self):
        n = self.u16(); b = self.raw(n)
        try:
            return b.decode('utf-8')
        except UnicodeDecodeError:
            try:
                return b.decode('gbk')
            except Exception:
                return b.decode('utf-8', 'replace')


def read_payload(r, t):
    if t == TAG_BYTE: return r.i8()
    if t == TAG_SHORT: return r.i16()
    if t == TAG_INT: return r.i32()
    if t == TAG_LONG: return r.i64()
    if t == TAG_FLOAT: return r.f32()
    if t == TAG_DOUBLE: return r.f64()
    if t == TAG_BYTE_ARRAY:
        return r.raw(r.i32())
    if t == TAG_STRING: return r.string()
    if t == TAG_LIST:
        et = r.u8(); n = r.i32()
        return [read_payload(r, et) for _ in range(n)]
    if t == TAG_COMPOUND:
        out = {}
        while True:
            tt = r.u8()
            if tt == TAG_END: break
            name = r.string()
            out[name] = read_payload(r, tt)
        return out
    if t == TAG_INT_ARRAY:
        return [r.i32() for _ in range(r.i32())]
    if t == TAG_LONG_ARRAY:
        return [r.i64() for _ in range(r.i32())]
    raise ValueError('bad tag %d' % t)


def load(path):
    data = open(path, 'rb').read()
    if data[:2] == b'\x1f\x8b':
        data = gzip.decompress(data)
    r = Reader(data)
    t = r.u8()
    r.string()  # root name
    return read_payload(r, t)


def dump(path, indent=2):
    import json
    return json.dumps(load(path), indent=indent, default=lambda b: b.hex(), ensure_ascii=False)
