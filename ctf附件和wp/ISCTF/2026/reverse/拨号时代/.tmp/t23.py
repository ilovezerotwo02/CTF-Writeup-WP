import struct

import arm64
import t20

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())

ST = 0x3000000
BUF = 0x3010000
OUT = 0x3020000


def make():
    m = arm64.Mem()
    m.add(0x1000000, 0x20000)
    m.wr(0x1000000, 0x484, fw[0:0x484])
    m.wr(0x1010484, 0x1588, fw[0x484:0x484 + 0x1588])
    m.add(0x2000000, 0x80000)
    m.add(ST, 0x100)
    m.add(BUF, 0x2000)
    m.add(OUT, 0x100)
    cpu = arm64.CPU(m, prog, 0x1010484)
    cpu.ret_sentinel = 0xdead0000
    return m, cpu


MEM, CPU = make()


def run(se, x1, x3=None):
    m = MEM
    m.wr(ST, 16, x1)
    m.wr(BUF, 0x2000, b'\0' * 0x2000)
    m.wr(BUF, len(se), se)
    m.wr(OUT, 0x40, b'\0' * 0x40)
    CPU.SP = 0x2070000
    CPU.X = [0] * 32
    CPU.X[0] = 0xb4
    CPU.X[1] = ST
    CPU.X[2] = BUF
    CPU.X[3] = len(se) if x3 is None else x3
    CPU.X[4] = OUT
    CPU.X[30] = 0xdead0000
    CPU.pc = 0x1010484
    try:
        CPU.run(maxsteps=50000000)
    except Exception as e:
        return ('EXC', repr(e), b'')
    return (CPU.X[0] & 0xffffffff, m.rd(OUT, 40).to_bytes(40, 'little'), b'')


# lost SRAM candidate: rounds 16..23 (u16)
lost16 = struct.pack('<8H', 0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b)
cands = {
    'lost16': lost16,
    'lost16_rev': lost16[::-1],
    'lost16_be': b''.join(struct.pack('>H', w) for w in
                          (0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b)),
    'lost20_23': struct.pack('<4H', 0x4e73, 0x81f6, 0xee20, 0x211b),
}
for tag, cid, hint, tr, se in [(0,) + t20.RECS[0][:4]]:
    pass

if __name__ == '__main__':
    for i, (cid, hint, tr, se) in enumerate(t20.RECS):
        pe = struct.unpack('<I', se[96:100])[0]
        print('==== rec%d payload_end=%d' % (i, pe))
        for name, v in cands.items():
            r = run(se, v, pe)
            print('  x1=%-12s ret=%s out=%s' % (name, r[0] if r[0] != 0x28 else 'OK(0x28)', r[1].hex()))
        for j, (_, h2, _, _) in enumerate(t20.RECS):
            r = run(se, h2, pe)
            print('  x1=hint%d      ret=%s out=%s' % (j, r[0] if r[0] != 0x28 else 'OK(0x28)', r[1].hex()))
