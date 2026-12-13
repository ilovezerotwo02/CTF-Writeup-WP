import struct

import arm64
import t20

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())
m = t20.make_cpu()
m.add(0x2000000, 0x80000)
ST = 0x3000000
BUF = 0x3010000
m.add(ST, 0x100)
m.add(BUF, 0x8000)

cid, hint, tr, se = t20.RECS[0]
m.wr(ST, 16, b'\0' * 16)
m.wr(BUF, 0x8000, b'\0' * 0x8000)
m.wr(BUF, len(se), se)
cpu = arm64.CPU(m, prog, 0x1010484)
cpu.ret_sentinel = 0xdead0000
cpu.SP = 0x2070000
cpu.X = [0] * 32
cpu.X[0] = 0xb4
cpu.X[1] = ST
cpu.X[2] = BUF
cpu.X[3] = len(se)
cpu.X[4] = 0x3001000
cpu.X[30] = 0xdead0000
cpu.pc = 0x1010484

orig = cpu.exec_one
log = []


def patched(mn, ops, addr):
    if 0x1010ab0 <= addr <= 0x1010ac8:
        log.append('%.8x %-6s %-28s w15=%08x w18=%08x C=%d Z=%d N=%d V=%d' %
                   (addr, mn, ' '.join(ops), cpu.get('w15'), cpu.get('w18'),
                    cpu.C, cpu.Z, cpu.N, cpu.Vf))
    r = orig(mn, ops, addr)
    if 0x1010ab0 <= addr <= 0x1010ac8:
        log.append('        -> C=%d Z=%d N=%d V=%d pc=%08x' % (cpu.C, cpu.Z, cpu.N, cpu.Vf, cpu.pc))
    return r


cpu.exec_one = patched
try:
    cpu.run(maxsteps=200000000)
except Exception as e:
    print('EXC', repr(e))
for line in log[:40]:
    print(line)
print('ret w0=%#x' % cpu.X[0])
