import itertools
import struct

import arm64

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())
m = arm64.Mem()
m.add(0x1000000, 0x20000)
m.wr(0x1000000, 0x484, fw[0:0x484])
m.wr(0x1010484, 0x1588, fw[0x484:0x484 + 0x1588])
cpu = arm64.CPU(m, prog, 0x1010484)
cpu.ret_sentinel = 0xdead0000
stk = 0x2000000
m.add(stk, 0x40000)
state = 0x3000000
m.add(state, 0x1000)
buf = 0x3010000
m.add(buf, 0x2000)
out = 0x3030000
m.add(out, 0x1000)


def call(a0, a1, a2, a3, a4, steps=20000000):
    cpu.SP = stk + 0x38000
    cpu.X = [0] * 32
    cpu.X[0] = a0
    cpu.X[1] = a1
    cpu.X[2] = a2
    cpu.X[3] = a3
    cpu.X[4] = a4
    cpu.X[30] = 0xdead0000
    cpu.pc = 0x1010484
    cpu.run(maxsteps=steps)
    return cpu.X[0]


sd = open('apk/assets/backup_session.bin', 'rb').read()
off = 12
cid = sd[off:off + 16]
hint = sd[off + 16:off + 32]
tl, sl = struct.unpack('<II', sd[off + 32:off + 40])
off += 40
tr = sd[off:off + tl]
ncal, nobs = struct.unpack('<II', tr[8:16])
caloff, obsoff = struct.unpack('<II', tr[24:32])
cals = [struct.unpack('<IHHIHH', tr[caloff + i * 16:caloff + i * 16 + 16]) for i in range(ncal)]

NAMES = ['round', 'kw', 'port', 'zero']


def enc(a, b):
    m.wr(buf, 8, struct.pack('<II', a & 0xffffffff, b & 0xffffffff))
    call(0xc7, 0, buf, 8, out)
    ob = bytes(m.rd(out + i, 1) for i in range(8))
    return struct.unpack('<H', ob[4:6])[0], ob


best = []
for order in itertools.permutations(NAMES, 2):
    hits = 0
    for (rnd, kw, res, port, cap, wd) in cals:
        vals = {'round': rnd, 'kw': kw, 'port': port, 'zero': 0}
        v, ob = enc(vals[order[0]], vals[order[1]])
        if v == cap:
            hits += 1
    if hits:
        print('ORDER %s -> %d/%d' % (order, hits, ncal))
    best.append((hits, order))
best.sort(reverse=True)
print('top:', best[:4])
print()
print('sample cal entry 0:', cals[0])
for order in itertools.permutations(NAMES, 2):
    vals = {'round': cals[0][0], 'kw': cals[0][1], 'port': cals[0][3], 'zero': 0}
    v, ob = enc(vals[order[0]], vals[order[1]])
    print('  %-18s -> out=%s val=%#06x  cap=%#06x' % (str(order), ob.hex(), v, cals[0][4]))
