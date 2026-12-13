"""链簿: 逐位 Hensel 解 A x = s (mod 2^16), 再求等价类与规范账页

A x = s, x ∈ R^16.  逐位: x_{t+1} = x_t + 2^t y, A y ≡ (s - A x_t)/2^t (mod 2)
每级解 GF(2) 线性方程组 (取自由变量为 0 的特解), 自由维每级独立。
最后枚举 ker A ∩ (im B)/im B 的等价类。
"""
import hashlib
import itertools
import json
import math

import numpy as np

R = 65536
N = 16
A = np.load('chain_A.npy').astype(object)
B = np.load('chain_B.npy').astype(object)
d = json.load(open('src/数据/链簿.json', encoding='utf-8'))
nonce = bytes.fromhex(d['nonce'])
s = [int(x) % R for x in d['syndrome']]
old = [int(x) for x in d['old']]
h = int(d['width'])


def matvec(M, v, mod=R):
    return [sum(int(M[i][j]) * v[j] for j in range(N)) % mod for i in range(N)]


def solve_gf2(Arows, brows, n=N):
    """解 sum_j A[i][j] y[j] = b[i] (mod 2). 返回 (特解, 核基)"""
    Aa = [[int(Arows[i][j]) % 2 for j in range(n)] + [int(brows[i]) % 2] for i in range(n)]
    piv = {}
    r = 0
    for c in range(n):
        pr = None
        for i in range(r, n):
            if Aa[i][c] % 2:
                pr = i
                break
        if pr is None:
            continue
        Aa[r], Aa[pr] = Aa[pr], Aa[r]
        for i in range(n):
            if i != r and Aa[i][c] % 2:
                Aa[i] = [(Aa[i][k] - Aa[r][k]) % 2 for k in range(n + 1)]
        piv[c] = r
        r += 1
    for i in range(r, n):
        if all(Aa[i][c] % 2 == 0 for c in range(n)) and Aa[i][n] % 2:
            return None, None
    x = [0] * n
    for c in sorted(piv):
        rw = piv[c]
        x[c] = (Aa[rw][n] + sum(Aa[rw][k] * x[k] for k in range(n))) % 2
    ker = []
    for fc in [c for c in range(n) if c not in piv]:
        v = [0] * n
        v[fc] = 1
        for c in sorted(piv):
            rw = piv[c]
            v[c] = sum(Aa[rw][k] * v[k] for k in range(n)) % 2
        ker.append(v)
    return x, ker


# 逐位提升, 收集每级的核 (用于最后枚举)
x = [0] * N
kernels = []
for t in range(16):
    mod = 1 << (t + 1)
    Ax = matvec(A, x, mod)
    resid = [((s[i] % mod) - Ax[i]) % mod for i in range(N)]
    assert all(r % (1 << t) == 0 for r in resid), (t, resid)
    b = [(resid[i] >> t) & 1 for i in range(N)]
    y, ker = solve_gf2(A, b)
    if y is None:
        raise SystemExit('level %d 不相容' % t)
    kernels.append(ker)
    x = [(x[j] + (y[j] << t)) % mod for j in range(N)]
print('x =', x)
print('A x == s (mod 65536):', matvec(A, x) == [v % R for v in s])

# 枚举 ker A 的全部元素 (ker A mod 65536 由各级核组合而成, 但结构复杂)
# 直接求 ker A mod 65536: 用同样的逐位方法解 A x = 0
def kernel_full(A, mod=R, n=N):
    """返回 ker(A mod 2^16) 的生成元 (作为 2^16 向量),数量小 (8)"""
    # 逐位: 先求 y1 解 A y=0 mod 2 (核维 3), 再提升
    x0, ker1 = solve_gf2([[A[i][j] for j in range(n)] for i in range(n)], [0] * n)
    level = [[0] * n]  # mod 2
    for t in range(15):
        mod2 = 1 << (t + 1)
        newlevel = []
        for base in level:
            Ax = matvec(A, base, mod2)
            b = [((0 - Ax[i]) % mod2 >> t) & 1 for i in range(n)]
            y, kker = solve_gf2([[A[i][j] for j in range(n)] for i in range(n)], b)
            if y is None:
                continue
            # 枚举核内全部
            for coef in itertools.product(range(2), repeat=len(kker)):
                yy = [(y[j] + sum(c * k[j] for c, k in zip(coef, kker))) % 2 for j in range(n)]
                nb = [(base[j] + (yy[j] << t)) % (mod2 * 2 if mod2 * 2 <= R else R) for j in range(n)]
                newlevel.append(nb)
        level = newlevel
        if len(level) > 64:
            break
    return level


kerA = kernel_full(A)
print('ker A 元素个数', len(kerA))
kerA = [v for v in kerA if matvec(A, v) == [0] * N]
print('ker A 验证后', len(kerA))
json.dump({'x': [str(v) for v in x], 'kerA': [[str(vv) for vv in v] for v in kerA]},
          open('chain_sol.json', 'w'))
