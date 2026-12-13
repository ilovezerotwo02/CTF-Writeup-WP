"""定位 0xb4 到底命中哪个 E405 出口，并 dump 关键内存。"""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'

# 所有 E405 / 成功 / 通用出口
SITES = {
    0x1010DF4: 'cmp w18,#6',
    0x1010DF8: 'b.lo -> E405(V<6)',
    0x1010DFC: 'ldrh w20,[sp+0x1040]',
    0x1010E00: 'cmp w20,#0x1000',
    0x1010E04: 'b.hi -> E405(ctx16>0x1000)',
    0x1010E20: 'cmp w10,w13(0x6d2b79f3)',
    0x1010E24: 'b.eq -> 0x10110d8',
    0x1010E28: 'cbz w20 -> 0x10110d8',
    0x1010E44: 'LZ start',
    0x1010EEC: 'w0=E405 (LZ terminator)',
    0x1010EFC: 'cmp w15,w17',
    0x1010F00: 'b.eq -> 0x1011938',
    0x10110DC: 'E405 site2',
    0x101176C: 'E405 site3',
    0x1011938: 'epilogue',
    0x1011934: 'E404?',
    0x101177C: 'E404 site',
}


def make_prog():
    p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                        '--start-address=0x1010484', '--stop-address=0x1011a0c',
                        cal93.FW], capture_output=True, text=True, errors='replace')
    return arm64.parse(p.stdout, 0x1010484, 0x1011a0c)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se = cal93.load_rec(0)
    endoff = struct.unpack_from('<I', se, 96)[0]
    sess = se[:endoff]
    data = open(cal93.SD, 'rb').read()
    hint = data[0xC + 16:0xC + 32]
    print('endoff=%d hint=%s' % (endoff, hint.hex()))

    prog = make_prog()
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)
    kb = mem.add(0x30000000, 0x100)
    kb[0:16] = hint
    sb = mem.add(0x30100000, 0x2000)
    sb[0:len(sess)] = sess
    mem.add(0x30200000, 0x200)

    cpu = arm64.CPU(mem, prog, 0x1010484)
    cpu.SP = 0x70070000
    cpu.set('x0', 0xB4)
    cpu.set('x1', 0x30000000)
    cpu.set('x2', 0x30100000)
    cpu.set('x3', len(sess))
    cpu.set('x4', 0x30200000)
    cpu.ret_sentinel = 0xDEAD0000

    log = []
    orig = cpu.exec_one

    def patched(mn, ops, addr):
        if addr in SITES:
            log.append((addr, SITES[addr],
                        {r: cpu.get(r) for r in ('w0', 'w6', 'w10', 'w13', 'w14', 'w15',
                                                 'w16', 'w17', 'w18', 'w19', 'w20', 'w24',
                                                 'w25', 'w30')}))
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=20_000_000)
    except Exception as e:
        log.append(('EXC', type(e).__name__, str(e)[:100]))
    print('w0 = %#x' % cpu.get('w0'))
    for a, tag, r in log[:60]:
        if a == 'EXC':
            print('EXC', tag, r)
        else:
            nz = {k: hex(v) for k, v in r.items() if v}
            print('%#x  %-26s %s' % (a, tag, nz))

    # dump ctx 区
    sp = 0x70070000 - 0x40f0
    ctx = bytes(mem.read(sp + 0x2040, 64))
    print('ctx[0:64] =', ctx.hex())
    print('u16@ctx =', hex(struct.unpack_from('<H', ctx, 0)[0]))
    print('ctx words =', [hex(x) for x in struct.unpack('<16I', ctx)])


if __name__ == '__main__':
    main()
