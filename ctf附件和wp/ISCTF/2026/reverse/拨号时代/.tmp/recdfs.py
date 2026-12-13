"""解 0xb4 的记录长度方程：把 8 个 ctx 字作为未知量，用「6 条记录恰好走到 endoff」做 DFS。

0x1010a00 起的反汇编（b24 已核）：
  S     = (~(seal + (((seal - ((seal*0x843)>>16)) & 0xFFFE) >> 1) >> 4)) & 31
  X     = ctx[(seal&7)] ^ ctx[((seal+3)&7)]
  V     = ror32(X, S) ^ u32@rec+4 ^ 0x6D2B79F7
  要求 6 <= V <= 0x1000，且 6 条记录累加恰好到 endoff
"""
import os
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
M = 0xFFFFFFFF
HERE = os.path.dirname(os.path.abspath(__file__))
SD = open(os.path.join(HERE, 'apk', 'assets', 'backup_session.bin'), 'rb').read()


def ror32(x, r):
    r &= 31
    x &= M
    return ((x >> r) | (x << (32 - r))) & M if r else x


def rol32(x, r):
    r &= 31
    x &= M
    return ((x << r) | (x >> (32 - r))) & M if r else x


def shift_of(seal):
    w10 = (seal * 0x843) >> 16
    w15 = (seal - w10) & 0xFFFE
    w10 = w10 + (w15 >> 1)
    w10 = (seal + (w10 >> 4)) & M
    return (~w10) & 31


def entries():
    n = struct.unpack_from('<I', SD, 8)[0]
    p, out = 12, []
    for _ in range(n):
        cap = SD[p:p + 16]; hint = SD[p + 16:p + 32]
        tl, sl = struct.unpack_from('<II', SD, p + 32)
        p += 40
        tr = SD[p:p + tl]; p += tl
        se = SD[p:p + sl]; p += sl
        out.append((cap, hint, tr, se))
    return out


def solve(sess, p0=0x80, nrec=6, endoff=None, verbose=True):
    if endoff is None:
        endoff = struct.unpack_from('<I', sess, 96)[0]
    sols = []
    known = {}

    def dfs(p, k, assign):
        if k == nrec:
            if p == endoff:
                sols.append(dict(assign))
            return
        if p + 8 > endoff:
            return
        typ = sess[p]
        if typ not in (0, 1):
            return
        seal = struct.unpack_from('<H', sess, p + 2)[0]
        u = struct.unpack_from('<I', sess, p + 4)[0]
        S = shift_of(seal)
        key = (seal & 7, (seal + 3) & 7)
        base = u ^ 0x6D2B79F7
        if key in assign:
            X = assign[key]
            V = ror32(X, S) ^ base
            if V < 6 or V > 0x1000:
                return
            dfs(p + 8 + V, k + 1, assign)
            return
        # 新 pair：枚举 V（受剩余预算约束：后面还有 nrec-k-1 条，每条至少 6 字节）
        remain = endoff - p - 8
        maxv = min(0x1000, remain - 6 * (nrec - k - 1))
        for V in range(6, maxv + 1):
            assign[key] = rol32(V ^ base, S)
            dfs(p + 8 + V, k + 1, assign)
            del assign[key]

    dfs(p0, 0, known)
    if verbose:
        print('solutions', len(sols))
        for s in sols[:10]:
            print('  ', s)
    return sols


def walk(sess, ctx, p0=0x80, nrec=6):
    endoff = struct.unpack_from('<I', sess, 96)[0]
    p = p0
    rows = []
    for k in range(nrec):
        typ = sess[p]
        seal = struct.unpack_from('<H', sess, p + 2)[0]
        u = struct.unpack_from('<I', sess, p + 4)[0]
        S = shift_of(seal)
        X = ctx[(seal & 7)] ^ ctx[((seal + 3) & 7)]
        V = ror32(X, S) ^ u ^ 0x6D2B79F7
        rows.append((p, typ, seal, u, V))
        p = p + 8 + V
    return p, rows


if __name__ == '__main__':
    es = entries()
    for i, (cap, hint, tr, se) in enumerate(es):
        endoff = struct.unpack_from('<I', se, 96)[0]
        print('=== entry%d endoff=%d slen=%d' % (i, endoff, len(se)))
        print(' payload head:', se[0x80:0x98].hex())
        sols = solve(se[:endoff], endoff=endoff)
