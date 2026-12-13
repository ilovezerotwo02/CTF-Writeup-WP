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

WATCH = {0x101176c, 0x1011774, 0x101177c, 0x1011934}
_orig = cpu.exec_one
last = []


def patched(mn, ops, addr):
    last.append(addr)
    if len(last) > 30:
        last.pop(0)
    if addr in WATCH:
        print('HIT %x  x5=%x sp=%x w18=%x' % (addr, cpu.X[5], cpu.SP, cpu.X[18] & 0xffffffff))
        print('  x2=%x x3=%x w10=%x w17=%x' % (cpu.X[2], cpu.X[3], cpu.X[10]&0xffffffff, cpu.X[17]&0xffffffff))
        print('  prev:', ' '.join('%x' % a for a in last[-12:]))
        raise SystemExit(0)
    return _orig(mn, ops, addr)


cpu.exec_one = patched


def call(a0, a1, a2, a3, a4, steps=20000000):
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
    recs.append((cid, hint, tr, se))

cid, hint, tr, se = recs[0]
m.wr(state, 16, hint)
m.wr(buf, len(se), se)
r = call(0xb4, state, buf, len(se), out)
print('ret', hex(r))
