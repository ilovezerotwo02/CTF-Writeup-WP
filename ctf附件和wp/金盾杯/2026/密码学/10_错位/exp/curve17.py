"""直接求解 M x = y mod 8 —— 使用标准 (非单位主元兼容的) 行最简形"""
import itertools
import json
import math

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
n = 40


def v2(x):
    return 99 if x == 0 else (x & -x).bit_length() - 1


def rref_mod2k(M, b, k, n):
    mod = 1 << k
    A = [[M[i][j] % mod for j in range(n)] + [b[i] % mod] for i in range(n)]
    row = 0
    piv = []
    for col in range(n):
        # 找 2-adic 赋值最小的行
        best = None
        for r in range(row, n):
            v = v2(A[r][col] % mod)
            if best is None or v < best[0]:
                best = (v, r)
        if best[0] >= k:
            continue
        v, pr = best
        A[row], A[pr] = A[pr], A[row]
        # 用 2^v 归一
        m2 = 1 << (k - v)
        rowv = A[row]
        rowv2 = [(rowv[t] // (1 << v)) % m2 for t in range(n + 1)]
        u = rowv2[col] % m2
        iu = pow(u, -1, m2)
        rowv2 = [(x * iu) % m2 for x in rowv2]
        A[row] = rowv2
        piv.append((row, col, v, m2))
        # 消去其他行: 需要 A[r][col] 能被 2^v 整除
        for r in range(n):
            if r == row:
                continue
            g = A[r][col] % mod
            if g == 0:
                continue
            if g % (1 << v):
                continue
            q = (g // (1 << v)) % mod
            A[r] = [(A[r][t] - q * rowv2[t]) % mod for t in range(n + 1)]
        row += 1
    # 一致性
    for r in range(row, n):
        if all(A[r][c] % mod == 0 for c in range(n)) and A[r][n] % mod:
            return None, A, piv
    return A, A, piv


A, _, piv = rref_mod2k(M, ys, 3, n)
if A is None:
    print('不相容')
else:
    free = [c for c in range(n) if c not in [x[1] for x in piv]]
    print('自由列', free)
    sols = []
    for vals in itertools.product(range(8), repeat=len(free)):
        x = [0] * n
        for c, val in zip(free, vals):
            x[c] = val
        for (r, col, v, m2) in reversed(piv):
            s = A[r][n] % m2
            for tt in range(col + 1, n):
                s = (s - A[r][tt] * x[tt]) % m2
            # 若 x[col] 未定 (mod m2 的剩余自由度 v 位), 取最小的一个
            cands = [s + t * m2 for t in range(1 << v)]
            cands = [c for c in cands if c < 8]
            if not cands:
                x[col] = None
                break
            x[col] = cands[0]
        if x[col] is None:
            continue
        if all(sum(M[i][j] * x[j] for j in range(n)) % 8 == ys[i] % 8 for i in range(n)):
            if x not in sols:
                sols.append(x[:])
    print('mod8 解数', len(sols))
    for s in sols[:5]:
        print(s)
