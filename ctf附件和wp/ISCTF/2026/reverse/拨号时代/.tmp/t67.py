import struct, hashlib, zipfile, sys
sys.path.insert(0, '.')
import t23

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')

cnt = struct.unpack_from('<I', arch, 8)[0]
off = 12
for i in range(cnt):
    _cid = arch[off:off+16]; _hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    _tr = arch[off+40:off+40+tl]; _se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl
    if i == 0:
        cid, hint, tr, se = _cid, _hint, _tr, _se
        pe = struct.unpack_from('<I', se, 96)[0]

nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]


class Sink:
    def __init__(self, init16):
        self.m, self.cpu = t23.make()
        for a in (0x3040000, 0x3050000, 0x3070000):
            self.m.add(a, 0x100)
        self.ST = 0x3040000
        self.OUT = 0x3050000
        self.IN = 0x3070000
        self.m.wr(self.ST, 16, init16)

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, inp)
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000
        cpu.X = [0] * 32
        cpu.X[0] = 0x93
        cpu.X[1] = self.ST
        cpu.X[2] = self.IN
        cpu.X[3] = 8
        cpu.X[4] = self.OUT
        cpu.X[30] = 0xdead0000
        cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        return cpu.X[0] & 0xffffffff, m.rd(self.OUT, 8).to_bytes(8, 'little')

    def state(self):
        return self.m.rd(self.ST, 16).to_bytes(16, 'little')


print('hint =', hint.hex())
for name, init in (('zero', bytes(16)), ('hint', hint)):
    s = Sink(init)
    ok = 0
    print('--- init', name)
    for (rnd, stim, port, cap) in OBS[:6]:
        ret, o = s.call(struct.pack('<II', rnd, stim))
        got = struct.unpack_from('<H', o, 4)[0]
        print('  round%-3d cap=%-6d out=%s got=%d %s' % (rnd, cap, o.hex(), got, 'OK' if got == cap else 'no'))
    # also try stimulus as (round,stim) vs (stim,round)
print('--- reversed pack test (zero init)')
s = Sink(bytes(16))
for (rnd, stim, port, cap) in OBS[:4]:
    ret, o = s.call(struct.pack('<II', stim, rnd))
    print('  round%-3d cap=%-6d out=%s' % (rnd, cap, o.hex()))
