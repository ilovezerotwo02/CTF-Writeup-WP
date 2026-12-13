"""正确求 M x = y (mod 8) 的模 8 解集

思路: 把问题拆成
  一级: M x0 = y (mod 2)   -> 解集是仿射空间 x0 + ker(M mod 2), ker 维数 2
  二级/三级: 固定 x0 后, 增量 h 满足 M h = (y - M x0)/2 (mod 4) ...
但更直接: 在 mod 8 上做 2-adic 行最简, 保留每行的真实模数精度, 再回代求解集。
"""
import itertools
import json

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
n = 40
K = 3


def v2(x):
    return 99 if x == 0 else (x & -x).bit_length() - 1


# 1) 用 mod 2 求秩、自由列、以及一组特解基底
A2 = [[M[i][j] % 2 for j in range(n)] + [ys[i] % 2] for i in range(n)]
r = 0
piv_cols = []
for c in range(n):
    pr = None
    for i in range(r, n):
        if A2[i][c]:
            pr = i
            break
    if pr is None:
        continue
    A2[r], A2[pr] = A2[pr], A2[r]
    for i in range(n):
        if i != r and A2[i][c]:
            A2[i] = [(A2[i][k] - A2[r][k]) % 2 for k in range(n + 1)]
    piv_cols.append(c)
    r += 1
free = [c for c in range(n) if c not in piv_cols]
print('mod2 秩', r, '自由列', free, '自由维', len(free))

# 2) 用 2-adic 提升: 从 mod2 解出发, 对每个 level 用线性化 (增量) 求解
#    关键: 增量方程在 mod 2 上解, 所以每次只需求 mod2 的核
# 建立 M mod 8 的精确矩阵
mod = 8
Ms = [[M[i][j] % mod for j in range(n)] for i in range(n)]
bs = [ys[i] % mod for i in range(n)]

# 求 mod2 核基
def gauss_kernel_rows(M, n, q=2):
    """返回 M (mod q) 的行最简 + 一个特解 (rhs=0)"""
    A = [[M[i][j] % q for j in range(n)] for i in range(n)]
    piv = {}
    r = 0
    for c in range(n):
        pr = None
        for i in range(r, n):
            if A[i][c] % q:
                pr = i
                break
        if pr is None:
            continue
        A[r], A[pr] = A[pr], A[r]
        for i in range(r + 1, n):
            if A[i][c] % q:
                f = A[i][c] * pow(A[r][c], -1, q) % q
                A[i] = [(A[i][k] - f * A[r][k]) % q for k in range(n)]
        piv[c] = r
        r += 1
    return piv, r


pivm, rkm = gauss_kernel_rows(M, n)
freec = [c for c in range(n) if c not in pivm]
print('核基自由列', freec)


def solve_affine(Mmat, bvec, mod, n):
    """返回解集的一个特解 + 核基 (在 Z/mod 上, 只处理 M 在该模下可逆部分)"""
    piv, rk = gauss_kernel_rows(Mmat, n, mod) if False else (None, None)
    return None


# 3) 直接枚举自由列 (只有 5 个: 检查哪 5 个)
print('自由列数', len(freec))

# 但因为秩 38, 自由 = 2. 枚举 mod 8 的 2 个自由变量 -> 64 组合, 回代其余 38 个
# 回代需要 mod 8 上的可逆主元; 若主元是偶数, 需处理
A = [[M[i][j] % mod for j in range(n)] + [bs[i]] for i in range(n)]
row = 0
pivinfo = []
for c in range(n):
    best = None
    for i in range(row, n):
        v = v2(A[i][c] % mod)
        if best is None or v < best[0]:
            best = (v, i)
    v, pr = best
    if v >= K:
        continue
    A[row], A[pr] = A[pr], A[row]
    pivinfo.append((row, c, v))
    m2 = 1 << (K - v)
    rowvv = [(A[row][t] // (1 << v)) % m2 for t in range(n + 1)]
    ivf = pow(rowvv[c] % m2, -1, m2)
    rowvv = [(x * ivf) % m2 for x in rowvv]
    A[row] = rowvv
    for i in range(n):
        if i == row:
            continue
        g = A[i][c] % mod
        if g == 0 or g % (1 << v):
            continue
        q = (g // (1 << v)) % mod
        A[i] = [(A[i][t] - q * rowvv[t]) % mod for t in range(n + 1)]
    row += 1

print('2-adic 主元', pivinfo)
freecols = [c for c in range(n) if c not in [x[1] for x in pivinfo]]
print('真正自由列', freecols)
sols = []
for vals in itertools.product(range(8), repeat=len(freecols)):
    x = [0] * n
    for c, val in zip(freecols, vals):
        x[c] = val
    # 回代: 从最后的行开始
    okall = True
    for (rw, col, v) in reversed(pivinfo):
        m2 = 1 << (K - v)
        s = A[rw][n] % m2
        for tt in range(n):
            if tt != col:
                s = (s - A[rw][tt] * x[tt]) % m2
        # x[col] = s (mod m2), 但需 0<=x[col]<8, 且 x[col] ≡ s mod m2
        cand = [s + t * m2 for t in range(1 << v) if s + t * m2 < 8]
        if not cand:
            okall = False
            break
        x[col] = cand[0]
    if not okall:
        continue
    if all(sum(Ms[i][j] * x[j] for j in range(n)) % 8 == bs[i] for i in range(n)):
        if x not in sols:
            sols.append(x[:])
print('mod 8 解数', len(sols))
json.dump({'sols8': [[str(v) for v in s] for s in sols]}, open('sols8.json', 'w'))
