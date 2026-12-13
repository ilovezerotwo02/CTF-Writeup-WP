"""修正版打点：在 0x1010df4..0x1011180 各关键 PC 打印真实 SP 与相对内存。"""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'

SITES = [0x10105b0, 0x10106b0, 0x10107dc, 0x1010890, 0x10109f0,
         0x1010ac8, 0x1010b68, 0x1010df4, 0x1010dfc, 0x1010e28,
         0x1010e44, 0x1010d8c, 0x10110d8, 0x1011178, 0x101117c,
         0x1011198, 0x10111a8, 0x10111c0]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                        '--start-address=0x1010484', '--stop-address=0x1011a0c',
                        cal93.FW], capture_output=True, text=True, errors='replace')
    prog = arm64.parse(p.stdout, 0x1010484, 0x1011a0c)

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

    cpu = arm64.CPU(mem, prog, 0x1010484)
    cpu.SP = 0x70070000
    for r, v in (('x0', 0xB4), ('x1', 0x30000000), ('x2', 0x30100000),
                 ('x3', len(sess)), ('x4', 0x30200000)):
        cpu.set(r, v)
    cpu.ret_sentinel = 0xDEAD0000

    seen = {}
    orig = cpu.exec_one

    def rd(addr, n):
        try:
            b, buf = mem._find(addr)
            o = addr - b
            return bytes(buf[o:o + n])
        except Exception:
            return b'??'

    def patched(mn, ops, addr):
        if addr in SITES:
            k = seen.get(addr, 0)
            if k < 2:
                seen[addr] = k + 1
                sp = cpu.SP
                print('%#x %-22s sp=%#x  x1=%s x5=%s w10=%s w16=%s w18=%s w20=%s w25=%s'
                      % (addr, mn + ' ' + ','.join(ops)[:18], sp,
                         hex(cpu.get('x1')), hex(cpu.get('x5')),
                         hex(cpu.get('w10')), hex(cpu.get('w16')),
                         hex(cpu.get('w18')), hex(cpu.get('w20')),
                         hex(cpu.get('w25'))))
                if addr in (0x1010dfc, 0x10110d8):
                    print('   [sp+0x1040..+0x1050] =', rd(sp + 0x1040, 16).hex())
                    print('   [sp+0x40..+0x60]     =', rd(sp + 0x40, 32).hex())
                    print('   [sp+0x2040..+0x2060] =', rd(sp + 0x2040, 32).hex())
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=20_000_000)
    except Exception as e:
        print('EXC', type(e).__name__, e)
    print('w0 =', hex(cpu.get('w0')), 'SP =', hex(cpu.SP))


if __name__ == '__main__':
    main()
