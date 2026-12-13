"""用 arm64 模拟器单步真跑 gate shellcode，与 gatelib.gate 复刻对比（非零输入）。"""
import subprocess
import sys
import traceback

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import arm64
import gatelib

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'

ELF = open('.tmp/gate.elf', 'rb').read()
BLOB = open('.tmp/gate_blob.bin', 'rb').read()

BASE = 0x100000
LO, HI = 0x100078, 0x100078 + len(BLOB)

p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                    '--start-address=%#x' % LO, '--stop-address=%#x' % HI,
                    '.tmp/gate.elf'],
                   capture_output=True, text=True, errors='replace')
PROG = arm64.parse(p.stdout, LO, HI)
print('prog entries', len(PROG))

OUT = 0x30000000
ARG = [0x30001000, 0x30002000, 0x30003000, 0x30004000, 0x30005000]


def run_gate_sim(p0, p1, p2, p3, p4, maxsteps=300000):
    mem = arm64.Mem()
    img = mem.add(BASE, 0x2000)
    img[0:len(ELF)] = ELF
    mem.add(0x70000000, 0x20000)
    ob = mem.add(OUT, 0x100)
    for a, buf in zip(ARG, (p0, p1, p2, p3, p4)):
        mem.add(a, 0x100)[0:len(buf)] = buf
    cpu = arm64.CPU(mem, PROG, LO)
    cpu.SP = 0x70010000
    cpu.set('x0', OUT)
    for i, a in enumerate(ARG):
        cpu.set('x%d' % (i + 1), a)
    cpu.ret_sentinel = 0xDEAD0000
    cpu.set('x30', 0xDEAD0000)
    for n in range(maxsteps):
        if cpu.pc == 0xDEAD0000:
            return bytes(ob[0:32])
        if cpu.pc not in cpu.idx:
            raise RuntimeError('pc %#x not in prog (step %d)' % (cpu.pc, n))
        addr, mn, ops = cpu.prog[cpu.idx[cpu.pc]]
        try:
            jumped = cpu.exec_one(mn, ops, addr)
        except Exception:
            print('FAIL step=%d pc=%#x  %s %s' % (n, addr, mn, ops))
            traceback.print_exc()
            raise
        if jumped is None:
            cpu.pc = addr + 4
        elif jumped in ('ret', 'exit'):
            return bytes(ob[0:32])
        else:
            cpu.pc = jumped
    raise RuntimeError('step limit')


CASES = [
    (bytes(16), bytes(32), bytes(32), bytes(16), bytes(32)),
    (bytes(range(16)), bytes(range(32)), bytes(range(32, 64)),
     bytes(range(16, 32)), bytes(range(64, 96))),
]

for i, (p0, p1, p2, p3, p4) in enumerate(CASES):
    ref = gatelib.gate(p0, p1, p2, p3, p4)
    try:
        sim = run_gate_sim(p0, p1, p2, p3, p4)
    except Exception as e:
        print('case%d SIM ERROR %r' % (i, e))
        continue
    print('case%d ref=%s' % (i, ref.hex()))
    print('      sim=%s  %s' % (sim.hex(), 'MATCH' if sim == ref else 'MISMATCH'))
