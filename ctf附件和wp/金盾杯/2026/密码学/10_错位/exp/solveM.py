"""M x = y mod N 精确求解 (N = 2^3 * odd)
在 mod 2^k 与 mod odd 上分别解, 再 CRT 组合。
"""
import json
import sys

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
n = 40
K2 = 3
ODD = N // 8
assert ODD * 8 == N


def solve_mod(M, b, mod, n):
    """返回 (解集参数): 若不相容返回 None;
       否则返回 (pivot_cols, A) 使 x[piv] 由自由变量表出"""
    A = [[M[i][j] % mod for j in range(n)] + [b[i] % mod] for i in range(n)]
    piv = []
    row = 0
    for col in range(n):
        pr = None
        for r in range(row, n):
            if math_gcd(A[r][col], mod) == 1:
                pr = r
                break
        if pr is None:
            continue
        A[row], A[pr] = A[pr], A[row]
        iv = pow(A[row][col] % mod, -1, mod)
        A[row] = [(x * iv) % mod for x in A[row]]
        for r in range(n):
            if r != row and A[r][col] % mod:
                f = A[r][col]
                A[r] = [(A[r][k] - f * A[row][k]) % mod for k in range(n + 1)]
        piv.append(col)
        row += 1
        if row == n:
            break
    # 检查相容: 剩余行
    for r in range(row, n):
        if all(A[r][c] % mod == 0 for c in range(n)) and A[r][n] % mod:
            return None
    return piv, A, row


def math_gcd(a, b):
    import math
    return math.gcd(a, b)


# odd 部分
res_odd = solve_mod(M, ys, ODD, n)
print('odd 部分可解:', res_odd is not None)
if res_odd:
    piv, A, rk = res_odd
    print('odd 秩', rk)

# 2^3 部分: 逐位 Hensel
M2 = [[x % 8 for x in row] for row in M]
b2 = [y % 8 for y in ys]
res2 = solve_mod(M2, b2, 8, n)
print('8 部分可解 (仅可逆主元):', res2 is not None)
if res2:
    piv2, A2, rk2 = res2
    print('8 秩(unit pivots)', rk2, 'piv', piv2)
