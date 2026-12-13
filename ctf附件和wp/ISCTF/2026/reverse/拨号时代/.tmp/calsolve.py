"""用 0x93 模型反解校准表：给定 (port, known, cap) 求未知状态。

校准项只给 known_word（诊断器注入值）和 captured（采样），未知的是当时 SRAM 的 4 个 u32。
先做可解性实验：固定前 3 个状态，暴力第 4 个看能否命中；或反过来用 12 条联合约束。
"""
import os
import sys
import struct
import itertools

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from model93 import samp93, rev16, M
import cal93


def load_trace(i=0):
    tr, se = cal93.load_rec(i)
    ncal, nobs, fit, width, coff, ooff = struct.unpack_from('<IIIIII', tr, 8)
    cal = [struct.unpack_from('<IHHIHH', tr, coff + j * 16) for j in range(ncal)]
    obs = [struct.unpack_from('<IIIHH', tr, ooff + j * 16) for j in range(nobs)]
    return tr, se, cal, obs


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se, cal, obs = load_trace(0)
    print('=== 用全零状态试 12 条校准 ===')
    st = [0, 0, 0, 0]
    for (r, kw, rsv, port, cap, w) in cal:
        got, _ = samp93(port, kw, st)
        print('  rnd=%2d known=%#06x port=%#010x want=%#06x got=%#06x %s'
              % (r, kw, port, cap, got, 'OK' if got == cap else '--'))

    print()
    print('=== 单字暴力：固定其余 3 字为 0，扫第 k 字 0..0xffffffff 不现实，'
          '改扫低 16 位看是否有解 ===')
    for k in range(4):
        for (r, kw, rsv, port, cap, w) in cal[:3]:
            sol = []
            for v in range(0, 0x10000):
                st2 = [0, 0, 0, 0]
                st2[k] = v
                got, _ = samp93(port, kw, st2)
                if got == cap:
                    sol.append(v)
                    if len(sol) > 4:
                        break
            print('  state[%d] low16, rnd=%d known=%#06x cap=%#06x -> %s'
                  % (k, r, kw, cap, [hex(x) for x in sol[:5]]))
