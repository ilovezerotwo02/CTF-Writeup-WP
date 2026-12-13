"""验证 0x93 = 采样编码器：enc(port, known, sram128) -> 4 字节采样，与 cal 的 cap 比对。"""
import os
import struct
import sys
import subprocess

import arm64

HERE = os.path.dirname(os.path.abspath(__file__))
OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
FW = os.path.join(HERE, 'apk', 'assets', 'dsp_handler.bin')
SD = os.path.join(HERE, 'apk', 'assets', 'backup_session.bin')


def dis(path, lo, hi):
    p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                        '--start-address=%#x' % lo, '--stop-address=%#x' % hi, path],
                       capture_output=True, text=True, errors='replace')
    return p.stdout


IMG = open(FW, 'rb').read()
SEG0 = IMG[0x0:0x484]
SEG1 = IMG[0x484:0x484 + 0x1588]
PROG = arm64.parse(dis(FW, 0x1010484, 0x10109a0), 0x1010484, 0x10109a0)


def enc(a, b, sram):
    """a = port word, b = known/stim word, sram = 4 u32. 返回 4 字节采样。"""
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(SEG0)] = SEG0
    mem.add(0x1010484, 0x2000)[0:len(SEG1)] = SEG1
    mem.add(0x70000000, 0x20000)
    ib = mem.add(0x30000000, 0x100)
    for i, w in enumerate(sram):
        struct.pack_into('<I', ib, i * 4, w & 0xFFFFFFFF)
    i2 = mem.add(0x30001000, 0x100)
    struct.pack_into('<II', i2, 0, a & 0xFFFFFFFF, b & 0xFFFFFFFF)
    ob = mem.add(0x30002000, 0x100)

    cpu = arm64.CPU(mem, PROG, 0x1010484)
    cpu.SP = 0x70010000
    cpu.set('x0', 0x93)
    cpu.set('x1', 0x30000000)
    cpu.set('x2', 0x30001000)
    cpu.set('x3', 8)
    cpu.set('x4', 0x30002000)
    cpu.ret_sentinel = 0xDEAD0000
    cpu.run(maxsteps=20000)
    return bytes(ob[4:8])


def load_rec(i):
    sd = open(SD, 'rb').read()
    n = struct.unpack_from('<I', sd, 8)[0]
    off = 12
    for k in range(n):
        tl, sl = struct.unpack_from('<II', sd, off + 32)
        off += 40
        tr = sd[off:off + tl]
        off += tl
        se = sd[off:off + sl]
        off += sl
        if k == i:
            return tr, se
    raise IndexError


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se = load_rec(0)
    ncal, nobs, fit, width, coff, ooff = struct.unpack_from('<IIIIII', tr, 8)
    print('ncal', ncal, 'nobs', nobs, 'width', width)

    sram = [0, 0, 0, 0]
    print('=== CAL with sram=0 ===')
    hit = 0
    for j in range(ncal):
        r, kw, rsv, port, capv, w = struct.unpack_from('<IHHIHH', tr, coff + j * 16)
        got = enc(port, kw, sram)
        ok = int.from_bytes(got[:2], 'little') == capv
        hit += ok
        print('  rnd=%2d known=%#06x port=%#010x want=%#06x got=%s %s'
              % (r, kw, port, capv, got.hex(), 'OK' if ok else '--'))
    print('cal hits', hit, '/', ncal)
