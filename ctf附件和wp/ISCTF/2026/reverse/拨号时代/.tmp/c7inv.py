"""c7 反解：给定 round 与 cap，求可能的 word（测依赖位数 + 反解）。"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cal93
from c7 import c7, parse_trace

M = 0xFFFFFFFF


def shifts(a):
    """返回 (s, t, w9)，c7 里用到的那几个量。"""
    q = (a * 0x24924925) >> 32
    t_ = (a - q) & M
    w9 = (q + (t_ >> 1)) & M
    w9 >>= 2
    w9 = (w9 - ((w9 << 3) & M)) & M
    w9 = (a + w9) & M
    return (w9 + 1) & 31, (w9 ^ 0xF) & 31, w9


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se = cal93.load_rec(0)
    cals, obs = parse_trace(tr)

    print('--- shifts per round ---')
    for a in range(20):
        s, t, w9 = shifts(a)
        print('  round=%-2d s=%2d t=%2d w9=%#010x' % (a, s, t, w9))

    print()
    print('--- c7 对 b 的 16 位依赖检验 ---')
    a = 6
    base = c7(a, 0x12345678)
    hi_diff = c7(a, 0x12345678 ^ 0x10000) != base
    print('  round=%d c7(b) vs c7(b^0x10000): %s' % (a, 'DEPENDS on high bits' if hi_diff else 'low16 only'))

    print()
    print('--- OBS 反解：暴力 b 低 16 位 ---')
    for (r, stim, port, cap, w) in obs:
        cands = []
        for lo in range(65536):
            if c7(r, lo) == cap:
                cands.append(lo)
        print('  rnd=%-2d port=%#010x stim=%#010x cap=%#06x -> %d candidates %s'
              % (r, port, stim, cap, len(cands),
                 ('[' + ','.join(hex(c) for c in cands[:8]) + (']' if len(cands) <= 8 else ',...]')) if cands else '[]'))
