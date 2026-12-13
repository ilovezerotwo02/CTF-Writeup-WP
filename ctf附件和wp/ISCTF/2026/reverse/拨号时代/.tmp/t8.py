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
tl, sl = struct.unpack('<II', sd[off + 32:off + 40])
off += 40
tr = sd[off:off + tl]
ncal, nobs = struct.unpack('<II', tr[8:16])
caloff, obsoff = struct.unpack('<II', tr[24:32])
cals = [struct.unpack('<IHHIHH', tr[caloff + i * 16:caloff + i * 16 + 16]) for i in range(ncal)]
obs = [struct.unpack('<IIIHH', tr[obsoff + i * 16:obsoff + i * 16 + 16]) for i in range(nobs)]


def enc(a, b):
    m.wr(buf, 8, struct.pack('<II', a & 0xffffffff, b & 0xffffffff))
    r = call(0xc7, 0, buf, 8, out)
    ob = bytes(m.rd(out + i, 1) for i in range(8))
    return r, struct.unpack('<H', ob[4:6])[0], ob


NAMES = ['round', 'stim', 'port', 'zero']
print('=== observations with op 0xc7 ===')
res = []
for order in itertools.permutations(NAMES, 2):
    hits = 0
    for (rnd, stim, port, cap, wd) in obs:
        vals = {'round': rnd, 'stim': stim, 'port': port, 'zero': 0}
        r, v, ob = enc(vals[order[0]], vals[order[1]])
        if v == cap:
            hits += 1
    res.append((hits, order))
res.sort(reverse=True)
for h, o in res[:6]:
    print('  %-18s %d/%d' % (str(o), h, nobs))

print()
print('=== op 0x93 stateful, sequential from calibration order ===')
# try: feed cal entries in physical order using op 0x93 with state carried,
# then check whether observed captured values match
for order in [('round', 'kw'), ('kw', 'round')]:
    m.wr(state, 16, b'\0' * 16)
    hits = 0
    for (rnd, kw, resv, port, cap, wd) in cals:
        vals = {'round': rnd, 'kw': kw}
        m.wr(buf, 8, struct.pack('<II', vals[order[0]], vals[order[1]]))
        r = call(0x93, state, buf, 8, out)
        ob = bytes(m.rd(out + i, 1) for i in range(8))
        v = struct.unpack('<H', ob[4:6])[0]
        if v == cap:
            hits += 1
    print('  0x93 seq %-16s %d/%d' % (str(order), hits, ncal))

print()
print('=== detailed obs dump with c7(round,stim) ===')
for (rnd, stim, port, cap, wd) in obs:
    r, v, ob = enc(rnd, stim)
    print('  round=%2d stim=%08x port=%08x cap=%#06x -> %#06x  %s'
          % (rnd, stim, port, cap, v, 'MATCH' if v == cap else ''))
