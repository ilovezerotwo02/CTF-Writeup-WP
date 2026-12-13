"""Test whether op 0x93 sink reproduces the archive `captured` values for some init state."""
import sys, struct, hashlib, zipfile, itertools
sys.path.insert(0, '.')
import t23

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
M32 = 0xffffffff
sha = lambda *a: hashlib.sha256(b''.join(a)).digest()


def parse_arch():
    n = struct.unpack_from('<I', arch, 8)[0]
    off = 12; out = []
    for _ in range(n):
        cid = arch[off:off+16]; hint = arch[off+16:off+32]
        tl, sl = struct.unpack_from('<II', arch, off+32)
        tr = arch[off+40:off+40+tl]; se = arch[off+40+tl:off+40+tl+sl]
        off += 40 + tl + sl
        out.append((cid, hint, tr, se))
    return out


RECS = parse_arch()
cid, hint, tr, se = RECS[0]
pe = struct.unpack_from('<I', se, 96)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
caloff = struct.unpack_from('<I', tr, 24)[0]
ncal = struct.unpack_from('<I', tr, 8)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(20)]
CAL = [struct.unpack_from('<IHHIHH', tr, caloff + 16*i) for i in range(ncal)]
DOBS = [struct.unpack_from('<IIII', diag, 16 + 16*i) for i in range(4)]
ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28, hex(ret)
M = out40[:32]
trnonce = tr[32:64]; sessnonce = se[16:48]
sha_diag = sha(diag); sha_der = sha(open('priv.der', 'rb').read())
SR = [0x8adf, 0xf9f3, 0xc9a2, 0x50d0, 0x67f6, 0x6c77, 0x66d7, 0xa654, 0x2d19, 0x1042,
      0xfecc, 0x8484, 0xfab6, 0x6d91, 0x6500, 0x491a, 0x6326, 0xaae7, 0x0e4a, 0xdfe1,
      0x4e73, 0x81f6, 0xee20, 0x211b]


def rev16(w):
    return ((w & 0xff) << 8) | ((w >> 8) & 0xff)


def enc(a, b):
    q = ((a * 0x24924925) & (M32 << 32)) >> 32
    q = (q + ((a - q) >> 1)) & M32
    q >>= 2
    base = (a + q - q * 8) & M32
    A = (b * 0x9e37 + a * 0x6d2b + 0x1f3d) & M32
    v = ((A << ((base + 1) & 31)) & 0xfffe) | ((A & 0xffff) >> ((base ^ 0xf) & 31))
    v ^= 0xa73d
    if a & 1:
        v = rev16(v)
    return v & 0xffff


class Sink:
    def __init__(self, init):
        self.m, self.cpu = t23.make()
        self.m.add(0x3040000, 0x100); self.m.add(0x3050000, 0x100); self.m.add(0x3070000, 0x100)
        self.ST = 0x3040000; self.OUT = 0x3050000; self.IN = 0x3070000
        self.m.wr(self.ST, 16, init)

    def state(self):
        return struct.unpack('<4I', self.m.rd(self.ST, 16).to_bytes(16, 'little'))

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, inp)
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000; cpu.X = [0]*32
        cpu.X[0] = 0x93; cpu.X[1] = self.ST; cpu.X[2] = self.IN
        cpu.X[3] = 8; cpu.X[4] = self.OUT
        cpu.X[30] = 0xdead0000; cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        o = m.rd(self.OUT, 8).to_bytes(8, 'little')
        return cpu.X[0] & M32, o


INITS = {
    'hint': hint, 'zero': bytes(16), 'M0': M[:16], 'M1': M[16:],
    'cnt0': sessnonce[:16], 'cnt1': sessnonce[16:],
    'srall0': b''.join(struct.pack('<H', w) for w in SR[:8]),
    'srall1': b''.join(struct.pack('<H', w) for w in SR[8:16]),
    'srall2': b''.join(struct.pack('<H', w) for w in SR[16:24]),
}

print('round stim cap   | best matches per init')
for nm, init in INITS.items():
    s = Sink(init)
    hits = 0
    detail = []
    for e in sorted(OBS, key=lambda x: x[0]):
        r, stim, port, cap = e
        st_before = s.state()
        rc, o = s.call(struct.pack('<II', r, stim))
        st_after = s.state()
        val = o[4] | (o[5] << 8)
        cands = []
        for q in st_before:
            cands += [(q & 0xffff), (q >> 16)]
        for q in st_after:
            cands += [(q & 0xffff), (q >> 16)]
        if val == cap:
            hits += 1
        for c in cands:
            if enc(r, c) == cap:
                hits += 1
                detail.append((r, hex(c)))
                break
    print('%s hits=%d %s' % (nm, hits, detail[:6]))
