import struct

import arm64

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())

ST = 0x3000000
SB = 0x3010000
SO = 0x3020000


def make():
    m = arm64.Mem()
    m.add(0x1000000, 0x20000)
    m.wr(0x1000000, 0x484, fw[0:0x484])
    m.wr(0x1010484, 0x1588, fw[0x484:0x484 + 0x1588])
    m.add(0x2000000, 0x80000)
    m.add(ST, 0x100)
    m.add(SB, 0x100)
    m.add(SO, 0x100)
    cpu = arm64.CPU(m, prog, 0x1010484)
    cpu.ret_sentinel = 0xdead0000
    return m, cpu


MEM, CPU = make()


def op93(state4, stim0, stim1):
    MEM.wr(ST, 16, struct.pack('<4I', *state4))
    MEM.wr(SB, 8, struct.pack('<2I', stim0 & 0xffffffff, stim1 & 0xffffffff))
    MEM.wr(SO, 8, b'\0' * 8)
    CPU.SP = 0x2070000
    CPU.X = [0] * 32
    CPU.X[0] = 0x93
    CPU.X[1] = ST
    CPU.X[2] = SB
    CPU.X[3] = 8
    CPU.X[4] = SO
    CPU.X[30] = 0xdead0000
    CPU.pc = 0x1010484
    CPU.run(maxsteps=20000)
    ns = struct.unpack('<4I', MEM.rd(ST, 16).to_bytes(16, 'little'))
    out = MEM.rd(SO, 8).to_bytes(8, 'little')
    return CPU.X[0], list(ns), out


if __name__ == '__main__':
    print(op93([1, 2, 3, 4], 0x1234, 0xdeadbeef))
    print(op93([0, 0, 0, 0], 0x1234, 0xdeadbeef))
