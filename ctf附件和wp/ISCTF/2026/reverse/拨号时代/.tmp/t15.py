import struct
import sys

import arm64

M32 = 0xffffffff


def rev16(w):
    return ((w & 0xff) << 8) | ((w >> 8) & 0xff)


def enc(a, b):
    q = (a * 0x24924925) >> 32
    q = (q + ((a - q) >> 1)) & M32
    q >>= 2
    base = (a + q - q * 8) & M32
    A = (b * 0x9e37 + a * 0x6d2b + 0x1f3d) & M32
    v = ((A << ((base + 1) & 31)) & 0xfffe) | ((A & 0xffff) >> ((base ^ 0xf) & 31))
    v ^= 0xa73d
    if a & 1:
        v = rev16(v)
    return v & 0xffff


fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())
m = arm64.Mem()
m.add(0x1000000, 0x20000)
m.wr(0x1000000, 0x484, fw[0:0x484])
m.wr(0x1010484, 0x1588, fw[0x484:0x484 + 0x1588])
cpu = arm64.CPU(m, prog, 0x1010484)
cpu.ret_sentinel = 0xdead0000
m.add(0x2000000, 0x80000)
m.add(0x20004000, 0x1000)
IN = 0x3000000
m.add(IN, 0x100)
OUT = 0x3001000
m.add(OUT, 0x100)

CASES = [(1, 0xffff), (0, 0x1234), (0, 0x0002), (1, 0x0000), (7, 0x5555), (1, 0x0001),
         (1, 0x1234), (6, 0x8000), (0, 0x0000), (0, 0x0003), (0, 0xffff), (0, 0x0001)]

bad = 0
for a, b in CASES:
    m.wr(IN, 8, struct.pack('<II', a, b))
    m.wr(OUT, 16, b'\0' * 16)
    cpu.SP = 0x2070000
    cpu.X = [0] * 32
    cpu.X[0] = 0xc7
    cpu.X[1] = 0
    cpu.X[2] = IN
    cpu.X[3] = 8
    cpu.X[4] = OUT
    cpu.X[30] = 0xdead0000
    cpu.pc = 0x1010484
    cpu.run(maxsteps=200000)
    got = m.rd(OUT, 8)
    v = (got >> 32) & 0xffff
    want = enc(a, b)
    flag = 'ok' if v == want else 'MISMATCH'
    if v != want:
        bad += 1
    print('a=%d b=%#06x  interp=%#06x %s pure=%#06x  ret=%#x rec=%s' %
          (a, b, v, flag, want, cpu.X[0], '%016x' % got))

print('interpreter mismatches:', bad)
