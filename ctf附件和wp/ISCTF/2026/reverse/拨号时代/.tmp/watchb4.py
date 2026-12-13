"""在 arm64 CPU 上加 watch，定位 0xb4 首次走到 0x101177c / 0x1011934 时各关键变量值。"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93

M = 0xFFFFFFFF
OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'


def make_prog():
    import subprocess
    p = subprocess.run([OBJDUMP, '-d', '-h', '--no-show-raw-insn',
                        '--start-address=0x1010484', '--stop-address=0x1011a0c',
                        cal93.FW], capture_output=True, text=True, errors='replace')
    return arm64.parse(p.stdout, 0x1010484, 0x1011a0c)


def run_watch(key16, session, watch=(), maxsteps=8_000_000):
    prog = make_prog()
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)
    kb = mem.add(0x30000000, 0x100)
    kb[0:16] = key16
    sb = mem.add(0x30100000, 0x2000)
    sb[0:len(session)] = session
    ob = mem.add(0x30200000, 0x200)

    cpu = arm64.CPU(mem, prog, 0x1010484)
    cpu.SP = 0x70070000
    cpu.set('x0', 0xB4)
    cpu.set('x1', 0x30000000)
    cpu.set('x2', 0x30100000)
    cpu.set('x3', len(session))
    cpu.set('x4', 0x30200000)
    cpu.ret_sentinel = 0xDEAD0000

    wset = set(watch)
    hits = []
    orig = cpu.exec_one

    def patched(mn, ops, addr):
        if addr in wset:
            regs = {r: cpu.get(r) for r in ('w10', 'w13', 'w14', 'w15', 'w17', 'w18', 'w19',
                                            'w0', 'x2', 'x5', 'x14', 'x17', 'x27', 'x23', 'w3')}
            hits.append((addr, mn, regs))
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=maxsteps)
    except Exception as e:
        hits.append(('EXC', type(e).__name__, str(e)[:80]))
    return cpu.get('w0'), hits, cpu


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se = cal93.load_rec(0)
    endoff = struct.unpack_from('<I', se, 96)[0]
    sess = se[:endoff]
    hint = None
    import chain_all
    data = open(cal93.SD, 'rb').read()
    hint = data[0xc + 16:0xc + 32]
    print('hint', hint.hex())
    watch = [0x1010a40, 0x1010a58, 0x1010a60, 0x1010a9c, 0x1010ab4, 0x1010ac0, 0x1010ac4,
             0x1010a1c, 0x1010a20, 0x1010a30, 0x1010a34, 0x1010a50, 0x1010a54]
    w0, hits, cpu = run_watch(hint, sess, watch)
    print('w0 = %#x' % w0)
    for h in hits[:40]:
        if h[0] == 'EXC':
            print('EXC', h[1], h[2])
        else:
            print('%#x %-8s' % (h[0], h[1]), {k: hex(v) if isinstance(v, int) else v for k, v in h[2].items() if v})
