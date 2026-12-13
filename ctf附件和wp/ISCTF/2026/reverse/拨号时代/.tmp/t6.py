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
m.add(0x20004000, 0x1000)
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

ncal, nobs, fit, sbits = struct.unpack('<IIII', tr[8:24])
caloff, obsoff = struct.unpack('<II', tr[24:32])
print('ncal=%d nobs=%d fit=%d caloff=%#x obsoff=%#x' % (ncal, nobs, fit, caloff, obsoff))

cals = []
for i in range(ncal):
    o = caloff + i * 16
    rnd, kw, res, port, cap, wd = struct.unpack('<IHHIHH', tr[o:o + 16])
    cals.append((rnd, kw, port, cap, wd))
obs = []
for i in range(nobs):
    o = obsoff + i * 16
    rnd, stim, port, cap, wd = struct.unpack('<IIIHH', tr[o:o + 16])
    obs.append((rnd, stim, port, cap, wd))

print('--- observations: try op 0xc7 with 8-byte input variants, compare out[4:6] to captured')
variants = {
    'stim,port': lambda r, s, p: struct.pack('<II', s, p),
    'round,stim': lambda r, s, p: struct.pack('<II', r, s),
    'stim,round': lambda r, s, p: struct.pack('<II', s, r),
    'stim,0': lambda r, s, p: struct.pack('<II', s, 0),
    'stim,stim': lambda r, s, p: struct.pack('<II', s, s),
}
for name, fn in variants.items():
    hits = 0
    for (rnd, stim, port, cap, wd) in obs:
        m.wr(buf, 8, fn(rnd, stim, port))
        r = call(0xc7, 0, buf, 8, out)
        ob = bytes(m.rd(out + i, 1) for i in range(8))
        val = struct.unpack('<H', ob[4:6])[0]
        if val == cap:
            hits += 1
    print('  c7 %-12s hits=%d/%d' % (name, hits, len(obs)))

print('--- op 0x93 with state all-zero, same variants')
for name, fn in variants.items():
    hits = 0
    for (rnd, stim, port, cap, wd) in obs:
        m.wr(buf, 8, fn(rnd, stim, port))
        m.wr(state, 16, b'\0' * 16)
        r = call(0x93, state, buf, 8, out)
        ob = bytes(m.rd(out + i, 1) for i in range(8))
        val = struct.unpack('<H', ob[4:6])[0]
        if val == cap:
            hits += 1
    print('  c93 %-12s hits=%d/%d' % (name, hits, len(obs)))
