"""按 DFS 得到的长度切分 0xb4 session 记录，并用记录内容特征筛掉错误解。"""
import os
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import recdfs

M = 0xFFFFFFFF


def records_of(sess, endoff, ctx, nrec=6, p0=0x80):
    p = p0
    rows = []
    for _ in range(nrec):
        if p + 8 > endoff:
            return None
        typ = sess[p]
        flag = sess[p + 1]
        seal = struct.unpack_from('<H', sess, p + 2)[0]
        u = struct.unpack_from('<I', sess, p + 4)[0]
        S = recdfs.shift_of(seal)
        X = ctx[(seal & 7)] ^ ctx[((seal + 3) & 7)]
        V = recdfs.ror32(X, S) ^ u ^ 0x6D2B79F7
        if V < 6 or V > 0x1000 or p + 8 + V > endoff:
            return None
        rows.append((p, typ, flag, seal, u, V, sess[p + 8:p + 8 + V]))
        p = p + 8 + V
    if p != endoff:
        return None
    return rows


def score(rows):
    """记录载荷的可信度打分：opcode 分布、是否有 CHT5、是否大量零。"""
    s = 0
    for (p, typ, flag, seal, u, V, body) in rows:
        if not body:
            s -= 5
            continue
        op = body[0]
        if op <= 0x0e:
            s += 3
        else:
            s -= 3
        if b'CHT5' in body or b'CHT' in body:
            s += 10
        # 记录体里常见 ASCII 路径/名字
        asc = sum(1 for b in body if 32 <= b < 127 or b == 0)
        if asc > len(body) * 0.9:
            s += 1
        if len(set(body)) <= 2:
            s -= 2
    return s


def main():
    es = recdfs.entries()
    for i, (cap, hint, tr, se) in enumerate(es):
        endoff = struct.unpack_from('<I', se, 96)[0]
        sess = se[:endoff]
        sols = recdfs.solve(sess, endoff=endoff, verbose=False)
        print('=== entry%d endoff=%d sols=%d' % (i, endoff, len(sols)))
        best = []
        for s in sols:
            # 由 XOR 对反推一组 ctx（自由选择 ctx[0]=0）
            ctx = [0] * 8
            for (a, b), X in s.items():
                ctx[a] ^= X if a != 0 else 0
            # 直接构造：把每个 pair 的 X 赋给 ctx[a]^ctx[b]，令 ctx[0]=0
            ctx = [0] * 8
            for (a, b), X in s.items():
                if a == 0:
                    ctx[b] = X
                elif b == 0:
                    ctx[a] = X
                else:
                    ctx[b] = ctx[a] ^ X if ctx[a] else X
            rows = records_of(sess, endoff, ctx)
            if not rows:
                continue
            best.append((score(rows), ctx, rows))
        best.sort(key=lambda x: -x[0])
        for sc, ctx, rows in best[:3]:
            print('  score=%d ctx=%s' % (sc, [hex(c) for c in ctx]))
            for (p, typ, flag, seal, u, V, body) in rows:
                print('    @%#05x t=%d f=%#04x seal=%#06x V=%3d %s' % (p, typ, flag, seal, V, body.hex()))


if __name__ == '__main__':
    main()
