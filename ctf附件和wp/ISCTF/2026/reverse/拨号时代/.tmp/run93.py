"""用 arm64.py 执行 dsp_handler.bin 的 0x93 采样编码，验证 12 条校准。"""
import subprocess
import struct
import sys

import arm64

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'


def dis(path, lo, hi):
    p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                        '--start-address=%#x' % lo, '--stop-address=%#x' % hi, path],
                       capture_output=True, text=True, errors='replace')
    return p.stdout


import os
FW = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'apk', 'assets', 'dsp_handler.bin')
text = dis(FW, 0x1010484, 0x1010a00)
prog = arm64.parse(text)

IMG = open(FW, 'rb').read()
# PT_LOAD: va 0x1000000 filesz 0x484 ; va 0x1010484 filesz 0x1588
SEG0 = IMG[0x0:0x484]
SEG1 = IMG[0x484:0x484 + 0x1588]


def call93(w8, w9, x1words, verbose=False):
    """w8=x2[0], w9=x2[1], x1 = 4 words. 返回 x4 的 8 字节。"""
    mem = arm64.Mem()
    b0 = mem.add(0x1000000, 0x1000)
    b0[0:len(SEG0)] = SEG0
    b1 = mem.add(0x1010484, 0x2000)
    b1[0:len(SEG1)] = SEG1
    # 栈
    mem.add(0x70000000, 0x20000)
    # 输入 x1
    ib = mem.add(0x30000000, 0x100)
    for i, w in enumerate(x1words):
        struct.pack_into('<I', ib, i * 4, w & 0xFFFFFFFF)
    # 输入 x2
    i2 = mem.add(0x30001000, 0x100)
    struct.pack_into('<II', i2, 0, w8 & 0xFFFFFFFF, w9 & 0xFFFFFFFF)
    # 输出 x4
    ob = mem.add(0x30002000, 0x100)

    cpu = arm64.CPU(mem, prog, 0x1010484)
    cpu.SP = 0x70010000
    cpu.set('x0', 0x93)
    cpu.set('x1', 0x30000000)
    cpu.set('x2', 0x30001000)
    cpu.set('x3', 8)
    cpu.set('x4', 0x30002000)
    cpu.set('x30', 0xDEAD0000)   # ret sentinel 之外的哨兵
    cpu.ret_sentinel = 0xDEAD0000
    try:
        cpu.run(maxsteps=20000)
    except Exception as e:
        return None, 'EXC %s' % e
    return bytes(ob[:8]), 'ok w0=%#x' % cpu.get('w0')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    # 先用全 0 试跑，确认模拟器能走通
    out, st = call93(0, 0, [0, 0, 0, 0])
    print('zero-input ->', st, out.hex() if out else None)

    # 用第一条校准：round=1, known=0xffff, port=0x41000804, cap=0xfa1f
    # 猜测 x2=[round, port] 或 [port, round]；x1 未知（128 位 SRAM）
    for order in ('round,port', 'port,round'):
        a, b = (1, 0x41000804) if order == 'round,port' else (0x41000804, 1)
        out, st = call93(a, b, [0, 0, 0, 0])
        print(order, '->', st, out.hex() if out else None)
