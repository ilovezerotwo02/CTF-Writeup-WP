"""0x93 采样器的纯 Python 模型 + 与 ARM64 模拟器交叉验证。

对应 dsp_handler.bin 0x101049c（命令 0x93，要求 w3==8）：
  x1 = 4 个 u32 状态（**会被原地更新**，即移位寄存器）
  x2 = [port_word, known_or_stim_word]
  x4 = 输出 8 字节：x4[0]=(port&1)<<2, x4[1:3]=u16 8, x4[3]=0x41, x4[4:6]=采样
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

M = 0xFFFFFFFF


def ror32(x, r):
    r &= 31
    x &= M
    return ((x >> r) | (x << (32 - r))) & M if r else x


def rev16(x):
    x &= 0xFFFF
    return ((x & 0xFF) << 8) | ((x >> 8) & 0xFF)


def samp93(a, b, st):
    """返回 (sample16, new_state[4])。"""
    s0, s1, s2, s3 = [x & M for x in st]
    a &= M
    b &= M

    d = (3 * a + 5) & M
    h = ((d * 0x08421085) >> 32) & M
    w14 = (h + ((d - h) & M) // 2) & M
    w13 = (d + (w14 >> 4)) & M
    w13 = (~w13) & M                       # mvn

    v18 = ((((7 * a) & M) * 0xF0F0F0F1) >> 36) & M

    w0a = (b ^ ((s0 << 11) & M)) & M
    w15a = (w0a ^ s0) & M
    w14b = ((s3 >> 19) ^ (w15a >> 8)) & M
    w15b = (s3 ^ w15a) & M
    w14c = (w14b ^ w15b) & M               # 也是新的 x1[3]
    w13b = ror32((s1 ^ s3) & M, w13 & 31)
    w13c = (w13b ^ ror32(w14c, 25)) & M

    w9 = (w13c ^ b ^ s2) & M
    w9 = w9 >> (((7 * a) - 17 * v18) & 31)
    w9 = (w9 * 0x9E37) & M
    w9 = (w9 + a * 0x6D2B) & M
    w9 = (w9 + 0x1F3D) & M

    q = ((a * 0x24924925) >> 32) & M
    w17 = (q + ((a - q) & M) // 2) & M
    w15c = (w17 >> 2) & M
    w15c = (w15c - ((w15c << 3) & M)) & M
    w15c = (a + w15c) & M

    lo = ((w9 << ((w15c + 1) & 31)) & M) & 0xFFFE
    hi = (w9 & 0xFFFF) >> ((w15c ^ 0xF) & 31)
    v = ((lo | hi) ^ 0xA73D) & M

    out = rev16(v) if (a & 1) else (v & 0xFFFF)
    return out & 0xFFFF, [s1, s2, s3, w14c]


def run_chain(port, words, st0=(0, 0, 0, 0)):
    """按顺序喂一串 known/stim，返回采样列表与最终状态。"""
    st = list(st0)
    outs = []
    for w in words:
        o, st = samp93(port, w, st)
        outs.append(o)
    return outs, st


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    import struct
    import cal93
    import random

    cases = [(0, 0, [0, 0, 0, 0]),
             (0x41000800, 0x1234, [0x11111111, 0x22222222, 0x33333333, 0x44444444]),
             (0x41000804, 0xFFFF, [0xdeadbeef, 0xcafebabe, 0x01020304, 0x05060708]),
             (0x41000800, 0, [0xffffffff, 0, 1, 2])]
    rnd = random.Random(1234)
    for _ in range(10):
        cases.append((rnd.choice([0x41000800, 0x41000804]),
                      rnd.getrandbits(16),
                      [rnd.getrandbits(32) for _ in range(4)]))

    bad = 0
    for a, b, st in cases:
        got = cal93.enc(a, b, st)
        want, _ = samp93(a, b, st)
        okv = int.from_bytes(got[:2], 'little') == want
        bad += 0 if okv else 1
        print('a=%#010x b=%#06x emu=%#06x model=%#06x %s'
              % (a, b, int.from_bytes(got[:2], 'little'), want, 'OK' if okv else 'MISMATCH'))
    print('model check', 'ALL OK' if bad == 0 else 'FAIL(%d)' % bad)
