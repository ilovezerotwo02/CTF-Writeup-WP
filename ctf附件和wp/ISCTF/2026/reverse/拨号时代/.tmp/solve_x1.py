"""反推 0xb4 的 x1 启动态。

记录循环里 w18 = 该条记录的载荷长度：
  V = ror(ctx[(t+3)&7] ^ ctx[t&7], S) ^ rec_u32(+4) ^ 0x6d2b79f5
  S 只由 rec 的 seal(u16@+2) 决定
  必须 6 <= V <= 0x1000（否则 E404）
载荷区 271 字节 = 6*8 + sum(V)，故 sum(V) = 223。

这里枚举 V0，解出 X = ctx[3]^ctx[0] = rol(V^C, S)，再看其它 5 条是否同时成立。
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cal93

M = 0xFFFFFFFF


def rol(v, s):
    s &= 31
    return ((v << s) | (v >> (32 - s))) & M if s else v & M


def ror(v, s):
    s &= 31
    return ((v >> s) | (v << (32 - s))) & M if s else v & M


def span(seal):
    """复刻 0x1010a64..0x1010a9c 里算出的 ror 位数。"""
    w17 = seal
    w10 = (w17 * 0x843) & M
    w10 >>= 16
    w15 = (w17 - w10) & 0xFFFE
    w10 = (w10 + (w15 >> 1)) & M
    w10 = (w17 + (w10 >> 4)) & M
    return (~w10) & 31


def records(se, endoff):
    """按 8 字节头 + payload 的假设切；payload 长度用解码值回填，这里只取头。"""
    out = []
    p = 128
    while p + 8 <= endoff:
        out.append((se[p], se[p + 1], struct.unpack_from('<H', se, p + 2)[0],
                    struct.unpack_from('<I', se, p + 4)[0], p))
        # 长度未知，先按最小 8 走；实际切分由 V 决定，这里靠总数约束求解
        break
    return out


def heads(se, endoff):
    """记录头必须由长度切开，因此先按 V 假设做整体求解：
    对每条记录，seal 与 u32 只有在正确切分位置读取才有意义。
    这里改用贪心：给定 X，逐条算 V 并前移。"""
    res = []
    p = 128
    for _ in range(6):
        if p + 8 > endoff:
            return None, res
        t, fl = se[p], se[p + 1]
        seal = struct.unpack_from('<H', se, p + 2)[0]
        u32 = struct.unpack_from('<I', se, p + 4)[0]
        res.append((t, fl, seal, u32, p))
        p += 8
        break
    return None, res


def decode(se, endoff, X):
    """给定 X，顺序解出 6 条记录的长度。"""
    lens = []
    p = 128
    for i in range(6):
        if p + 8 > endoff:
            return None
        seal = struct.unpack_from('<H', se, p + 2)[0]
        u32 = struct.unpack_from('<I', se, p + 4)[0]
        S = span(seal)
        C = u32 ^ 0x6D2B79F5
        V = ror(X, S) ^ C
        if not (6 <= V <= 0x1000):
            return None
        lens.append(V)
        p += 8 + V
    if p != endoff:
        return None
    return lens


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se = cal93.load_rec(0)
    endoff = struct.unpack_from('<I', se, 96)[0]
    print('endoff=%d, payload=%d' % (endoff, endoff - 128))

    # 记录 0 的头
    seal0 = struct.unpack_from('<H', se, 130)[0]
    u32_0 = struct.unpack_from('<I', se, 132)[0]
    S0 = span(seal0)
    C0 = u32_0 ^ 0x6D2B79F5
    print('rec0 seal=%#06x u32=%#010x S=%d C=%#010x' % (seal0, u32_0, S0, C0))

    sols = []
    for V0 in range(6, 0x1001):
        X = rol(V0 ^ C0, S0)
        lens = decode(se, endoff, X)
        if lens:
            sols.append((X, lens))
    print('solutions: %d' % len(sols))
    for X, lens in sols[:20]:
        print('  X=%#010x lens=%s sum=%d' % (X, lens, sum(lens)))
