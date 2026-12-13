"""Lua 5.4 bytecode undump — corrected (code is raw 4-byte instructions)."""
import io
import struct
import zipfile


class R:
    def __init__(self, b):
        self.b = b
        self.p = 0

    def u8(self):
        v = self.b[self.p]
        self.p += 1
        return v

    def size(self):
        x = 0
        while True:
            b = self.b[self.p]
            self.p += 1
            x = (x << 7) | (b & 0x7f)
            if b & 0x80:
                return x

    def integer(self):
        v = struct.unpack_from('<q', self.b, self.p)[0]
        self.p += 8
        return v

    def number(self):
        v = struct.unpack_from('<d', self.b, self.p)[0]
        self.p += 8
        return v

    def string(self):
        n = self.size()
        if n == 0:
            return None
        s = self.b[self.p:self.p + n - 1]
        self.p += n - 1
        return s

    def take(self, n):
        s = self.b[self.p:self.p + n]
        self.p += n
        return s


def proto(r):
    p = {}
    p['source'] = r.string()
    p['linedefined'] = r.size()
    p['lastlinedefined'] = r.size()
    p['numparams'] = r.u8()
    p['is_vararg'] = r.u8()
    p['maxstacksize'] = r.u8()
    n = r.size()
    raw = r.take(4 * n)
    p['code'] = list(struct.unpack('<%dI' % n, raw))
    kn = r.size()
    ks = []
    for _ in range(kn):
        t = r.u8()
        if t == 0:
            ks.append(('nil', None))
        elif t == 1:
            ks.append(('bool', r.u8()))
        elif t == 3:
            ks.append(('int', r.integer()))
        elif t == 19:
            ks.append(('flt', r.number()))
        elif t == 4:
            ks.append(('sstr', r.string()))
        elif t == 20:
            ks.append(('lstr', r.string()))
        else:
            raise ValueError('const tag %d at %d' % (t, r.p - 1))
    p['k'] = ks
    nu = r.size()
    p['upvals'] = [tuple(r.take(3)) for _ in range(nu)]
    np = r.size()
    p['protos'] = [proto(r) for _ in range(np)]
    # debug
    nline = r.size()
    p['lineinfo'] = list(r.take(nline))
    nabs = r.size()
    p['abslineinfo'] = list(r.take(8 * nabs))
    nloc = r.size()
    p['locvars'] = []
    for _ in range(nloc):
        nm = r.string()
        p['locvars'].append((nm, r.size(), r.size()))
    nup = r.size()
    p['upnames'] = [r.string() for _ in range(nup)]
    return p


def load(data):
    assert data[:4] == b'\x1bLua'
    r = R(data)
    r.p = 4
    assert r.u8() == 0x54, 'not Lua 5.4'
    r.u8()
    r.take(6)
    r.u8(); r.u8(); r.u8()
    r.integer()
    r.number()
    return proto(r), r.p


def walk(p, d=0):
    ind = '  ' * d
    print('%sproto %d..%d params=%d vararg=%d stack=%d code=%d k=%d sub=%d' %
          (ind, p['linedefined'], p['lastlinedefined'], p['numparams'],
           p['is_vararg'], p['maxstacksize'], len(p['code']), len(p['k']),
           len(p['protos'])))
    for i, (t, v) in enumerate(p['k']):
        print('%s  K[%d] %s %r' % (ind, i, t, v))
    for q in p['protos']:
        walk(q, d + 1)


if __name__ == '__main__':
    z = zipfile.ZipFile('../拨号时代.apk')
    zs = zipfile.ZipFile(io.BytesIO(z.read('assets/pool.snapshot')))
    lua = zs.read('relay.lua')
    m, used = load(lua)
    print('parsed, consumed %d / %d' % (used, len(lua)))
    walk(m)
