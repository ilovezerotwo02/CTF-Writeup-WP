"""记录每条 record 的实际 w10 / type / seal / V，看真实边界。"""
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
    SP0 = 0x70070000
    cpu.SP = SP0
    for r, v in (('x0', 0xB4), ('x1', 0x30000000), ('x2', 0x30100000),
                 ('x3', len(sess)), ('x4', 0x30200000)):
        cpu.set(r, v)
    cpu.ret_sentinel = 0xDEAD0000

    orig = cpu.exec_one
    rows = []

    def patched(mn, ops, addr):
        if addr == 0x1010a00 or addr == 0x10109f0:
            rows.append(('loophead', cpu.get('w10'), cpu.get('w18')))
        if addr == 0x1010ac8:
            rows.append(('rec', cpu.get('w10'), cpu.get('x14'),
                         cpu.get('w25'), cpu.get('w18')))
        if addr == 0x1010df4:
            rows.append(('V', cpu.get('w10'), cpu.get('w18'), cpu.get('w20')))
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=80_000_000)
    except Exception as e:
        print('EXC', type(e).__name__, str(e)[:80])
    print('w0 =', hex(cpu.get('w0')))
    print('sess base = 0x30100000, endoff =', endoff)
    for r in rows[:40]:
        if r[0] == 'rec':
            print('REC w10=%#x x14_off=%#x w25(flag)=%#x w18(prev V)=%#x'
                  % (r[1], r[2] - 0x30100000, r[3], r[4]))
        elif r[0] == 'V':
            print('  V  w10=%#x w18=%#x w20=%#x' % (r[1], r[2], r[3]))
        else:
            print('LOOP w10=%#x w18=%#x' % (r[1], r[2]))


if __name__ == '__main__':
    main()
