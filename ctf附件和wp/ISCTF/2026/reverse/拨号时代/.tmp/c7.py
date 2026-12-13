"""0xc7 = 无状态采样编码器。用它验证 12 条校准项（known_word 注入）。"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cal93

M = 0xFFFFFFFF


def rev16(v):
    return ((v & 0xFF) << 8) | ((v >> 8) & 0xFF)


def c7(a, b):
    q = (a * 0x24924925) >> 32
    t = (a - q) & M
    w9 = (q + (t >> 1)) & M
    w9 >>= 2
    w10 = (a * 0x6d2b + b * 0x9e37 + 0x1f3d) & M
    w9 = (w9 - ((w9 << 3) & M)) & M
    w9 = (a + w9) & M
    w11 = (w9 + 1) & M
    w12 = w10 & 0xFFFF
    sh9 = (w9 ^ 0xF) & M
    w10 = (w10 << (w11 & 31)) & M
    w9b = w12 >> (sh9 & 31)
    w10 &= 0xFFFE
    v = (w9b | w10) ^ 0xA73D
    return v if (a & 1) == 0 else rev16(v)


def parse_trace(tr):
    ncal, nobs, fit, width = struct.unpack_from('<IIII', tr, 8)
    coff = struct.unpack_from('<I', tr, 24)[0]
    ooff = struct.unpack_from('<I', tr, 28)[0]
    cals = []
    for i in range(ncal):
        rnd, known, rsv, port, cap, wid = struct.unpack_from('<IHHIHH', tr, coff + 16 * i)
        cals.append((rnd, known, port, cap, wid))
    obs = []
    for i in range(nobs):
        rnd, stim, port, cap, wid = struct.unpack_from('<IIIHH', tr, ooff + 16 * i)
        obs.append((rnd, stim, port, cap, wid))
    return cals, obs


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se = cal93.load_rec(0)
    cals, obs = parse_trace(tr)
    fields = {
        'round': lambda r, k, p, c: r,
        'known': lambda r, k, p, c: k,
        'port': lambda r, k, p, c: p,
        'portlo': lambda r, k, p, c: p & 0xFFFF,
        'porthi': lambda r, k, p, c: (p >> 16) & 0xFFFF,
        'zero': lambda r, k, p, c: 0,
        'cap': lambda r, k, p, c: c,
    }
    best = []
    for an, af in fields.items():
        for bn, bf in fields.items():
            hit = 0
            det = []
            for (r, k, p, c, w) in cals:
                got = c7(af(r, k, p, c), bf(r, k, p, c))
                ok = got == c
                hit += ok
                det.append((r, k, p, c, got, ok))
            best.append((hit, an, bn, det))
    best.sort(reverse=True)
    for hit, an, bn, det in best[:5]:
        print('c7 a=%-7s b=%-7s hit=%d/12' % (an, bn, hit))
        if hit >= 10:
            for r, k, p, c, got, ok in det:
                print('   rnd=%-2d known=%#06x port=%#010x want=%#06x got=%#06x %s'
                      % (r, k, p, c, got, 'OK' if ok else '--'))
