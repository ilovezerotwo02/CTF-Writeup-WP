import struct
import sys

import arm64

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())

m = arm64.Mem()
m.add(0x1000000, 0x20000)
m.wr(0x1000000, fw[0:0x484])
m.wr(0x1010484, fw[0x484:0x484 + 0x1588])

ST = 0x3000000
SB = 0x3010000
SO = 0x3020000
m.add(ST, 0x100)
m.add(SB, 0x100)
m.add(SO, 0x100)

cpu = arm64.CPU(m, prog, 0x1010484)
cpu.ret_sentinel = 0xdead0000
m.add(0x2000000, 0x80000)

HOOK = [0x101055c]
cap = {}


def run93(stim0, stim1, state_words):
    m.wr(ST, 16, b''.join(struct.pack('<I', w & 0xffffffff) for w in state_words))
    m.wr(SB, 8, struct.pack('<II', stim0 & 0xffffffff, stim1 & 0xffffffff))
    m.wr(SO, 8, b'\0' * 8)
    cpu.SP = 0x2070000
    cpu.X = [0] * 32
    cpu.X[0] = 0x93
    cpu.X[1] = ST
    cpu.X[2] = SB
    cpu.X[3] = 8
    cpu.X[4] = SO
    cpu.X[30] = 0xdead0000
    cpu.pc = 0x1010484
    cap['w9'] = None
    orig = cpu.exec_one

    def patched(mn, ops, addr):
        if addr in HOOK:
            cap['w9'] = cpu.get('w9')
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=200000)
    finally:
        cpu.exec_one = orig
    newstate = struct.unpack('<4I', m.rd(ST, 16).to_bytes(16, 'little'))
    out = m.rd(SO, 8).to_bytes(8, 'little')
    return cap['w9'], newstate, out


w9, ns, out = run93(0x1234, 0xffff, [1, 2, 3, 4])
print('smoke w9=%s newstate=%s out=%s' % (w9 and hex(w9), [hex(x) for x in ns], out.hex()))

# linearity check
import random
random.seed(1)
ok = True
for _ in range(3):
    a = [random.getrandbits(32) for _ in range(4)]
    b = [random.getrandbits(32) for _ in range(4)]
    c = [a[i] ^ b[i] for i in range(4)]
    wa, _, _ = run93(0x55, 0x1234, a)
    wb, _, _ = run93(0x55, 0x1234, b)
    wc, _, _ = run93(0x55, 0x1234, c)
    if wa is None:
        continue
    if (wa ^ wb) != wc:
        ok = False
        print('NONLINEAR', hex(wa), hex(wb), hex(wc))
print('linearity_ok', ok)

# verify emulator op93 == enc tail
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


bad = 0
for k in range(6):
    a = random.getrandbits(16)
    t = random.getrandbits(32)
    st = [random.getrandbits(32) for _ in range(4)]
    w9, ns, out = run93(a, t, st)
    got = struct.unpack('<H', out[4:6])[0]
    shift = (7 * a - 17 * 0xf0f0f0f1) & 31
    pred = enc(a, (w9 >> shift) if w9 is not None else 0)
    if got != pred:
        bad += 1
        print('MISMATCH a=%04x t=%08x w9=%s shift=%d got=%04x pred=%04x' %
              (a, t, w9 and hex(w9), shift, got, pred))
print('enc_tail_mismatches', bad, '/6')
