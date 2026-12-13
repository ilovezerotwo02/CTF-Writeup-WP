"""打点：谁写 sp+0x1040 区；并在最终 hash 处 dump w14/w6/w26 与 out 内容。"""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
base_sp = 0x70070000 - 0x40f0
TGT1 = base_sp + 0x1040
TGT2 = base_sp + 0x1042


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

    # watch writes to sp+0x1040
    writes = []
    orig_wr = mem.wr

    def wr(addr, size, val):
        if addr <= TGT1 < addr + size or TGT1 <= addr < TGT1 + 0x40:
            writes.append((cpu.pc, addr - base_sp, size, val))
        return orig_wr(addr, size, val)

    mem.wr = wr

    fin = []
    orig = cpu.exec_one

    def patched(mn, ops, addr):
        if addr == 0x101117c:
            fin.append(dict(w10=cpu.get('w10'), w14=cpu.get('w14'), w6=cpu.get('w6'),
                            w26=cpu.get('w26'), w19=cpu.get('w19'), w20=cpu.get('w20'),
                            w16=cpu.get('w16'), w18=cpu.get('w18')))
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=20_000_000)
    except Exception as e:
        print('EXC', e)
    print('w0 =', hex(cpu.get('w0')))
    print('\nwrites near sp+0x1040 (first 25):')
    for w in writes[:25]:
        print('  pc=%#x off=+%#x size=%d val=%s' % (w[0], w[1], w[2], hex(w[3]) if isinstance(w[3], int) else w[3]))
    print('total writes:', len(writes))
    print('\nfinal-hash sites:', fin)
    base, buf = mem._find(base_sp)
    o = base_sp - base
    print('\nout[0x30] =', bytes(buf[o + 0x40:o + 0x70]).hex())
    print('as text  =', bytes(buf[o + 0x40:o + 0x70]))
    print('sp+0x1040 region =', bytes(buf[o + 0x1040:o + 0x1060]).hex())


if __name__ == '__main__':
    main()
