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
m.add(stk, 0x80000)
m.add(0x20004000, 0x1000)
state = 0x3000000
m.add(state, 0x1000)
buf = 0x3010000
m.add(buf, 0x2000)
out = 0x3030000
m.add(out, 0x1000)


def call(a0, a1, a2, a3, a4, steps=80000000):
    cpu.SP = stk + 0x70000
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
recs = []
for i in range(3):
    cid = sd[off:off + 16]
    hint = sd[off + 16:off + 32]
    tl, sl = struct.unpack('<II', sd[off + 32:off + 40])
    off += 40
    tr = sd[off:off + tl]
    off += tl
    se = sd[off:off + sl]
    off += sl
    pe = struct.unpack('<I', se[96:100])[0]
    recs.append((cid, hint, tr, se, pe))
    print('rec%d pe=%d seslen=%d' % (i, pe, sl))

for si, (cid, myhint, tr, se, pe) in enumerate(recs):
    for hi, (cid2, hint, tr2, se2, pe2) in enumerate(recs):
        m.wr(state, 16, hint)
        m.wr(buf, 0x2000, b'\0' * 0x2000)
        m.wr(buf, len(se), se)
        for i in range(64):
            m.wr(out + i, 1, 0)
        try:
            r = call(0xb4, state, buf, pe, out)
            res = '%#x' % r
            if r == 0x28:
                res += '  OK out=' + bytes(m.rd(out + i, 1) for i in range(40)).hex()
        except Exception as e:
            res = 'EXC %s' % e
        print('sess%d+state%d pe=%d: %s' % (si, hi, pe, res))
