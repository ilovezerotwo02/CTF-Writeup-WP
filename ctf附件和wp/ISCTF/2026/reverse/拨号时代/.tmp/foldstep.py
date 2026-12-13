"""单步跟踪 0x1011110..0x1011174 的向量折叠，逐指令打印 w14/v5。"""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'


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
    cpu.SP = 0x70070000
    for r, v in (('x0', 0xB4), ('x1', 0x30000000), ('x2', 0x30100000),
                 ('x3', len(sess)), ('x4', 0x30200000)):
        cpu.set(r, v)
    cpu.ret_sentinel = 0xDEAD0000

    orig = cpu.exec_one
    n = [0]

    def patched(mn, ops, addr):
        if 0x1011108 <= addr < 0x1011180:
            n[0] += 1
            if n[0] < 200:
                print('%#x %-34s w14=%#010x w15=%#010x w16=%#010x v5=%s'
                      % (addr, (mn + ' ' + ','.join(ops))[:34],
                         cpu.get('w14'), cpu.get('w15'), cpu.get('w16'),
                         [hex(x) for x in cpu.V[5]]))
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=60_000_000)
    except Exception as e:
        print('EXC', type(e).__name__, e)
    print('final w0 =', hex(cpu.get('w0')))
    print('V3 =', [hex(x) for x in cpu.V[3]], 'V4 =', [hex(x) for x in cpu.V[4]])


if __name__ == '__main__':
    main()
