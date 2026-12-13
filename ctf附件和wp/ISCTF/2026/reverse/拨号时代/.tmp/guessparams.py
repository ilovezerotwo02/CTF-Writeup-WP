"""猜测 0x93 的 x2 参数来自校准项的哪个字段：穷举 (a,b) 映射 × 初始状态，看哪条能复现 cap。"""
import os
import sys
import struct
import itertools

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from model93 import samp93, M
import cal93


def load_trace(i=0):
    tr, se = cal93.load_rec(i)
    ncal, nobs, fit, width, coff, ooff = struct.unpack_from('<IIIIII', tr, 8)
    cal = [struct.unpack_from('<IHHIHH', tr, coff + j * 16) for j in range(ncal)]
    obs = [struct.unpack_from('<IIIHH', tr, ooff + j * 16) for j in range(nobs)]
    return tr, se, cal, obs


CAND = {
    'round': lambda e: e[0],
    'known': lambda e: e[1],
    'port': lambda e: e[3],
    'portlo': lambda e: e[3] & 0xFFFF,
    'porthi': lambda e: (e[3] >> 16) & 0xFFFF,
    'zero': lambda e: 0,
    'cap': lambda e: e[4],
}

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se, cal, obs = load_trace(0)

    ST0 = [(0, 0, 0, 0),
           (0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF),
           (0x11111111, 0x22222222, 0x33333333, 0x44444444)]

    best = []
    for na, fa in CAND.items():
        for nb, fb in CAND.items():
            for st in ST0:
                hit = 0
                for e in cal:
                    got, _ = samp93(fa(e), fb(e), list(st))
                    hit += (got == e[4])
                if hit:
                    best.append((hit, na, nb, st[0]))

    best.sort(reverse=True)
    print('=== cal 匹配排行（共 12 条）===')
    for hit, na, nb, s0 in best[:12]:
        print('  hit=%2d  a=%-8s b=%-8s st0=%#x' % (hit, na, nb, s0))

    if not best:
        print('  全部 0 命中')

    # 也试 observation：cap 应等于 samp93(a,b,?) 且 port 决定 lane
    print()
    print('=== obs 用 cap 反查 a/b 组合（仅看 hit>0）===')
    best2 = []
    for na, fa in CAND.items():
        for nb, fb in CAND.items():
            for st in ST0:
                hit = 0
                for e in obs:
                    got, _ = samp93(fa(e), fb(e), list(st))
                    hit += (got == e[3])
                if hit:
                    best2.append((hit, na, nb))
    best2.sort(reverse=True)
    for hit, na, nb in best2[:10]:
        print('  hit=%2d  a=%-8s b=%-8s' % (hit, na, nb))
    if not best2:
        print('  全部 0 命中')
