"""打印 fold 循环结束时的 w14 与所需值，判断模拟器是否忠实。"""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
M32 = 0xFFFFFFFF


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
    info = {}

    def patched(mn, ops, addr):
        if addr == 0x1011178:
            info['w14'] = cpu.get('w14')
            info['w6'] = cpu.get('w6')
            info['w26'] = cpu.get('w26')
            info['v3'] = list(cpu.V[3])
            info['v4'] = list(cpu.V[4])
            FR = cpu.SP
            b3, bu3 = mem._find(FR)
            o3 = FR - b3
            info['text'] = bytes(bu3[o3 + 0x40:o3 + 0x70])
            info['n'] = cpu.get('w20')
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=60_000_000)
    except Exception as e:
        print('EXC', type(e).__name__, e)
    print('w0   =', hex(cpu.get('w0')))
    if not info:
        print('0x1011178 not reached')
        return
    print('w26  =', hex(info['w26']))
    print('v3   =', [hex(x) for x in info['v3']])
    print('v4   =', [hex(x) for x in info['v4']])
    print('text =', info['text'], 'n =', info['n'])
    print('w14  = %#010x' % info['w14'])
    print('w6   = %#010x' % info['w6'])
    print('need w14 = %#010x' % (info['w6'] ^ M32))


if __name__ == '__main__':
    main()
