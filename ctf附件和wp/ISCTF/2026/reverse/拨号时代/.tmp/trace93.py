"""单步 trace dsp_handler 的 0x93，逐指令打印寄存器和内存，用来对齐纯 Python 模型。"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93

M = 0xFFFFFFFF
REGS = ['w0', 'w5', 'w8', 'w9', 'w10', 'w11', 'w12', 'w13', 'w14', 'w15',
        'w16', 'w17', 'w18', 'x1', 'x4']


def trace93(a, b, sram):
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x20000)
    ib = mem.add(0x30000000, 0x100)
    for i, w in enumerate(sram):
        struct.pack_into('<I', ib, i * 4, w & M)
    i2 = mem.add(0x30001000, 0x100)
    struct.pack_into('<II', i2, 0, a & M, b & M)
    mem.add(0x30002000, 0x100)

    cpu = arm64.CPU(mem, cal93.PROG, 0x1010484)
    cpu.SP = 0x70010000
    cpu.set('x0', 0x93)
    cpu.set('x1', 0x30000000)
    cpu.set('x2', 0x30001000)
    cpu.set('x3', 8)
    cpu.set('x4', 0x30002000)
    cpu.ret_sentinel = 0xDEAD0000

    print('--- trace a=%#010x b=%#06x sram=%s' % (a, b, [hex(x) for x in sram]))
    for _ in range(400):
        if cpu.pc == cpu.ret_sentinel or cpu.pc not in cpu.idx:
            break
        i = cpu.idx[cpu.pc]
        addr, mn, ops = cpu.prog[i]
        before = {r: cpu.get(r) for r in REGS}
        nxt = addr + 4
        jumped = cpu.exec_one(mn, ops, addr)
        if jumped is None:
            cpu.pc = nxt
        elif jumped in ('ret', 'exit'):
            print('%#x %-28s RET' % (addr, mn + ' ' + ','.join(ops)))
            break
        else:
            cpu.pc = jumped
        diff = [r for r in REGS if cpu.get(r) != before[r]]
        s = ' '.join('%s=%#x' % (r, cpu.get(r)) for r in diff)
        print('%#x %-28s %s' % (addr, mn + ' ' + ','.join(ops), s))
    print('sram after:', [hex(struct.unpack_from('<I', ib, i * 4)[0]) for i in range(4)])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    trace93(0x41000800, 0x1234, [0x11111111, 0x22222222, 0x33333333, 0x44444444])
