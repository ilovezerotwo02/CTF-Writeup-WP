"""正确求解 M x = y mod 8 (含非单位主元), 再 CRT 到 mod N"""
import hashlib
import itertools
import json
import math

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
n = 40
ODD = N // 8


def v2(x):
    if x == 0:
        return 99
    return (x & -x).bit_length() - 1


def solve_mod2k(M, b, k, n):
    """返回 (piv, A, mod): 行 r 表示 x[col] + sum_{tt!=col} A[r][tt] x[tt] = A[r][n] (mod 2^(k-v))"""
    mod = 1 << k
    A = [[M[i][j] % mod for j in range(n)] + [b[i] % mod] for i in range(n)]
    piv = []
    row = 0
    for col in range(n):
        best = None
        for r in range(row, n):
            v = v2(A[r][col] % mod)
            if best is None or v < best[0]:
                best = (v, r)
        v, pr = best
        if v >= k:
            continue
        A[row], A[pr] = A[pr], A[row]
        piv.append((row, col, v))
        # 该行方程: sum A[row][t] x[t] = A[row][n]  (mod 2^k)
        # 但只用 mod 2^(k-v) 精度消元
        m2 = 1 << (k - v)
        for t in range(n + 1):
            A[row][t] = A[row][t] % (1 << k)
        # 除以 2^v 并归一
        B = [(A[row][t] // (1 << v)) % m2 for t in range(n + 1)]
        ivf = pow(B[col] % m2, -1, m2)
        B = [(x * ivf) % m2 for x in B]
        A[row] = B + [0] * 0
        # 用这一行消去其他行
        for r in range(n):
            if r == row:
                continue
            g = A[r][col] % mod
            if g == 0:
                continue
            if g % (1 << v):
                continue
            q = (g // (1 << v)) % mod
            A[r] = [(A[r][t] - q * B[t]) % mod for t in range(n + 1)]
        row += 1
        if row == n:
            break
    return piv, A, mod


piv, A, mod = solve_mod2k(M, ys, 3, n)
print('pivots', piv)
free = [c for c in range(n) if c not in [x[1] for x in piv]]
print('free cols', free)

sols = []
for vals in itertools.product(range(8), repeat=len(free)):
    x = [0] * n
    for c, val in zip(free, vals):
        x[c] = val
    ok = True
    # 回代 (从最后主元往上), 每个主元只确定 mod 2^(k-v)
    for (r, col, v) in reversed(piv):
        m2 = 1 << (3 - v)
        s = A[r][n] % m2
        for tt in range(n):
            if tt != col:
                s = (s - A[r][tt] * x[tt]) % m2
        # 解 x[col] ≡ s (mod m2) 且 0<=x[col]<8
        cands = [s + t * m2 for t in range(1 << v) if s + t * m2 < 8]
        if not cands:
            ok = False
            break
        # 选使全方程成立的; 先取第一个再验证
        x[col] = cands[0]
    if not ok:
        continue
    if all(sum(M[i][j] * x[j] for j in range(n)) % 8 == ys[i] % 8 for i in range(n)):
        if x not in sols:
            sols.append(x)
print('mod 8 解个数', len(sols))
for s in sols:
    print('  ', s)
