"""在 mod 8 上完整解 M x = y, 处理非单位主元 (2-adic 高斯消元)"""
import json
import math

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
n = 40
ODD = N // 8

print('列 1 与列 3 的 2-adic 赋值:')
for j in [1, 3]:
    vs = [0 if x else 99 for x in M]
    col = [M[i][j] for i in range(n)]
    v = min((x & -x).bit_length() - 1 for x in col if x)
    print('  col %d min v2 = %d' % (j, v))

# 在 Z/8 上用 2-adic 消元
def solve_mod2k(M, b, k, n):
    mod = 1 << k
    A = [[M[i][j] % mod for j in range(n)] + [b[i] % mod] for i in range(n)]
    piv = []          # (row, col, valuation)
    row = 0
    for col in range(n):
        # 找最小 valuation
        best = None
        for r in range(row, n):
            if A[r][col] % mod:
                v = ((A[r][col] % mod) & -(A[r][col] % mod)).bit_length() - 1
                if best is None or v < best[0]:
                    best = (v, r)
        if best is None:
            continue
        v, pr = best
        if v >= k:
            continue
        A[row], A[pr] = A[pr], A[row]
        piv.append((row, col, v))
        # 归一化: 除以 2^v (只在能整除时)
        f = A[row][col] >> v
        ivf = pow(f, -1, mod >> v)
        A[row] = [((x >> v) * ivf) % (mod >> v) for x in A[row]]
        # 该行现在 "模 mod/2^v" 意义下主元为 1
        # 消去其他行该列
        for r in range(n):
            if r != row and A[r][col] % mod:
                g = A[r][col]
                # 需 g 被 2^v 整除才可消 (否则保留)
                if g % (1 << v) == 0:
                    q = (g >> v) % mod
                    A[r] = [(A[r][t] - q * A[row][t]) % mod for t in range(n + 1)]
        row += 1
        if row == n:
            break
    return piv, A, row, mod


piv, A, rk, mod = solve_mod2k(M, ys, 3, n)
print('2-adic 秩(按行列式意义)', rk)
print('主元 (row,col,v):', piv)
leftover = [r for r in range(rk, n)]
bad = [r for r in leftover if any(A[r][c] % mod for c in range(n))]
print('剩余非零行', bad)
incon = [r for r in leftover if all(A[r][c] % mod == 0 for c in range(n)) and A[r][n] % mod]
print('不相容行', incon)
print('相容:', not incon)
