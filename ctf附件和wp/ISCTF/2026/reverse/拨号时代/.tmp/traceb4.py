"""trace 0xb4：在 4 个错误分支处停下，打印触发条件。"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93
import runb4

ERRS = {0x1010a44: 'cbnz w10 (ctx[0x2c] != 0)',
        0x1010a60: 'b.ne (len != ctx[0x20])',
        0x1010ac4: 'b.lo (range check 1)',
        0x1010b74: 'b.hi (range check 2)'}


def trace(key16, session, maxsteps=400000):
    prog, _ = runb4.make_prog()
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)
    kb = mem.add(0x30000000, 0x100)
    kb[0:len(key16)] = key16
    sb = mem.add(0x30100000, 0x2000)
    sb[0:len(session)] = session
    mem.add(0x30200000, 0x200)

    cpu = arm64.CPU(mem, prog, 0x1010484)
    cpu.SP = 0x70070000
    cpu.set('x0', 0xB4)
    cpu.set('x1', 0x30000000)
    cpu.set('x2', 0x30100000)
    cpu.set('x3', len(session))
    cpu.set('x4', 0x30200000)
    cpu.ret_sentinel = 0xDEAD0000

    steps = 0
    while True:
        if cpu.pc == cpu.ret_sentinel or cpu.pc not in cpu.idx:
            print('ended pc=%#x w0=%#x steps=%d' % (cpu.pc, cpu.get('w0'), steps))
            return
        if cpu.pc in ERRS:
            print('!! hit error branch at %#x : %s' % (cpu.pc, ERRS[cpu.pc]))
            for r in ['w10', 'w17', 'w19', 'w0', 'x5', 'x14', 'x2', 'w3', 'w15']:
                print('   %s=%#x' % (r, cpu.get(r)))
            return
        i = cpu.idx[cpu.pc]
        addr, mn, ops = cpu.prog[i]
        nxt = addr + 4
        j = cpu.exec_one(mn, ops, addr)
        cpu.pc = nxt if j is None else (cpu.ret_sentinel if j in ('ret', 'exit') else j)
        steps += 1
        if steps > maxsteps:
            print('step limit at %#x' % cpu.pc)
            return


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se = cal93.load_rec(0)
    endoff = struct.unpack_from('<I', se, 96)[0]
    trace(bytes(16), se[:endoff])
