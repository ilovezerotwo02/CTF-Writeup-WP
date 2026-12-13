import struct, hashlib, zipfile, sys
sys.path.insert(0, '.')
import arm64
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
    """Stateful op 0x93 sink: call(8-byte input) -> 8-byte output, state persists."""

    def __init__(self):
        self.m, self.cpu = t23.make()
        self.m.add(0x3040000, 0x100)
        self.m.add(0x3050000, 0x100)
        self.ST = 0x3040000
        self.OUT = 0x3050000
        self.m.wr(self.ST, 16, bytes(16))

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(0x3060000, 8, inp) if False else None
        m.add(0x3061000, 0x100) if False else None
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000
        cpu.X = [0] * 32
        cpu.X[0] = 0x93
        cpu.X[1] = self.ST
        cpu.X[2] = 0x3070000
        cpu.X[3] = 8
        cpu.X[4] = self.OUT
        cpu.X[30] = 0xdead0000
        cpu.pc = 0x1010484
        m.wr(0x3070000, 8, inp)
        cpu.run(maxsteps=2000000)
        return cpu.X[0] & 0xffffffff, m.rd(self.OUT, 8).to_bytes(8, 'little')


s = Sink()
s.m.add(0x3070000, 0x100)

# replay archive observations in order (as stored in trace, physical order)
arc_out = []
for (rnd, stim, port, cap) in OBS:
    ret, o = s.call(struct.pack('<II', rnd, stim))
    arc_out.append((ret, o))
print('after archive: state =', s.m.rd(s.ST, 16).to_bytes(16, 'little').hex())
for i, (ret, o) in enumerate(arc_out[:4]):
    print(' arc', i, hex(ret), o.hex())

dg = []
for (rnd, stim, port, cap) in DOBS:
    ret, o = s.call(struct.pack('<II', rnd, stim))
    dg.append(o)
    print(' diag round', rnd, hex(ret), o.hex())
hex6_raw = b''.join(dg)
print('hex6_raw 32B =', hex6_raw.hex())
print('hex6 asciihex =', hex6_raw.hex().encode())
