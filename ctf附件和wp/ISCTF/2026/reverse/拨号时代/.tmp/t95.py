"""t95: DECISIVE test — does op 0x93 with some 16-byte init reproduce the archived 'captured' values?
Observation: op 0x93's 8-byte output record = [0:4] port (0x41000800|((round&1)<<2)), [4:6] encoded value.
OBS.captured should equal that encoded value. 24 rounds x 16 bits = 384 bits of constraint on 128-bit state.
"""
import sys, struct, zipfile
sys.path.insert(0, '.')
import t23

apk = zipfile.ZipFile('../拨号时代.apk')
arch = apk.read('assets/backup_session.bin'); diag = apk.read('assets/diagnostic_trace.bin')
n = struct.unpack_from('<I', arch, 8)[0]; off = 12; RECS = []
for _ in range(n):
    cid = arch[off:off+16]; hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    tr = arch[off+40:off+40+tl]; se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl; RECS.append((cid, hint, tr, se))

cid, hint, tr, se = RECS[0]
pe = struct.unpack_from('<I', se, 96)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(20)]
DOBS = [struct.unpack_from('<IIII', diag, 16 + 16*i) for i in range(4)]
ret, out40, _ = t23.run(se, hint, pe)
M = out40[:32]
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')
sessnonce = se[16:48]; trnonce = tr[32:64]

print('OBS physical (round, stim, port, captured):')
for e in OBS:
    print('  r%-3d stim %08x port %08x cap %5d 0x%04x' % (e[0], e[1], e[2], e[3], e[3]))
print('DOBS:', [(d[0], hex(d[1]), d[2], d[3]) for d in DOBS])


class Sink:
    def __init__(self, init):
        self.m, self.cpu = t23.make()
        for a in (0x3040000, 0x3050000, 0x3070000):
            self.m.add(a, 0x100)
        self.ST, self.OUT, self.IN = 0x3040000, 0x3050000, 0x3070000
        self.m.wr(self.ST, 16, init)

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, inp); m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000; cpu.X = [0]*32
        cpu.X[0] = 0x93; cpu.X[1] = self.ST; cpu.X[2] = self.IN
        cpu.X[3] = 8; cpu.X[4] = self.OUT; cpu.X[30] = 0xdead0000; cpu.pc = 0x1010484
        cpu.run(maxsteps=3000000)
        return cpu.X[0], m.rd(self.OUT, 8).to_bytes(8, 'little')


INITS = {'hint': hint, 'zero': bytes(16), 'sr0': SRAM[:16], 'sr32': SRAM[32:48],
         'M0': M[:16], 'M1': M[16:32], 'sn0': sessnonce[:16], 'sn1': sessnonce[16:32],
         'tn0': trnonce[:16], 'out32': out40[-16:]}
best = []
for inm, init in INITS.items():
    for lay, f in (('r,s', lambda e: struct.pack('<II', e[0], e[1])),
                   ('s,r', lambda e: struct.pack('<II', e[1], e[0]))):
        for onm, seq in (('phys', OBS), ('rnd', sorted(OBS, key=lambda x: x[0]))):
            s = Sink(init); hit = 0; got = []
            for e in seq:
                r, o = s.call(f(e))
                val = struct.unpack_from('<H', o, 4)[0]
                port = struct.unpack_from('<I', o, 0)[0]
                ok = (val == e[3]) and (port == e[2])
                hit += 1 if ok else 0
                got.append(val)
            # continue into diag
            dh = 0
            for e in DOBS:
                r, o = s.call(f(e))
                port = struct.unpack_from('<I', o, 0)[0]
                if port == e[2]:
                    dh += 1
            if hit or dh:
                print('%s %s %s obs_hit=%d/20 diag_port_ok=%d/4' % (inm, lay, onm, hit, dh))
            best.append((hit, inm, lay, onm, got))
best.sort(reverse=True)
print('BEST:', best[0][0], best[0][1], best[0][2], best[0][3])
print('got ', ['%04x' % v for v in best[0][4]])
print('want', ['%04x' % e[3] for e in OBS])
