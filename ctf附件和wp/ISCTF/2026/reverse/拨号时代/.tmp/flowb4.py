"""绕过所有校验分支，打到 0x1011914/0x1011928，确认是否走到写出。"""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'

SKIP_COND = {0x10110e0, 0x10110f4, 0x1011308, 0x1011654,
             0x10111b4, 0x10111bc, 0x10111d0, 0x10111dc,
             0x10111ec, 0x10111f8, 0x1011208, 0x1011218,
             0x1011228, 0x1011238, 0x1011248}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                        '--start-address=0x1010484', '--stop-address=0x1011a0c',
                        cal93.FW], capture_output=True, text=True, errors='replace')
    P = arm64.parse(p.stdout, 0x1010484, 0x1011a0c)

    tr, se = cal93.load_rec(0)
    endoff = struct.unpack_from('<I', se, 96)[0]
    sess = se[:endoff]
    hint = open(cal93.SD, 'rb').read()[0xC + 16:0xC + 32]

    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)
    mem.add(0x30000000, 0x100)[0:16] = hint
    mem.add(0x30100000, 0x2000)[0:len(sess)] = sess
    mem.add(0x30200000, 0x400)

    cpu = arm64.CPU(mem, P, 0x1010484)
    SP0 = 0x70070000
    cpu.SP = SP0
    for r, v in (('x0', 0xB4), ('x1', 0x30000000), ('x2', 0x30100000),
                 ('x3', len(sess)), ('x4', 0x30200000)):
        cpu.set(r, v)
    cpu.ret_sentinel = 0xDEAD0000

    orig = cpu.exec_one
    trace = []
    visited = set()

    def patched(mn, ops, addr):
        if addr in SKIP_COND:
            return None
        if addr == 0x1011184:          # 强制跳成功路径
            return 0x1011198
        visited.add(addr)
        if addr in (0x1011914, 0x101191c, 0x1011920, 0x1011924, 0x1011928,
                    0x1011930, 0x1011938, 0x101176c, 0x1011774, 0x101177c,
                    0x1011784, 0x10113f0, 0x1011448, 0x101145c, 0x1011608):
            trace.append(addr)
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    err = None
    try:
        cpu.run(maxsteps=400_000_000)
    except Exception as e:
        err = '%s: %s' % (type(e).__name__, str(e)[:100])
    print('err =', err, 'w0 =', hex(cpu.get('w0')))
    print('trace =', [hex(x) for x in trace])
    print('reach 0x1011928?', 0x1011928 in visited)
    print('reach 0x1011784?', 0x1011784 in visited)
    b2, bu2 = mem._find(0x30200000)
    print('x4 =', bytes(bu2[0:0x40]).hex())
    FR = SP0 - 0x40f0
    b3, bu3 = mem._find(FR)
    o3 = FR - b3
    print('text =', bytes(bu3[o3 + 0x40:o3 + 0x70]))


if __name__ == '__main__':
    main()
