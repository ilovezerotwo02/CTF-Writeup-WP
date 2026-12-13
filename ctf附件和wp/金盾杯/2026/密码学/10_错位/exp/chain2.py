"""链簿: 求解 Ax = s (mod 65536), x ≡ u + B v (mod 2^h), 按 B 的商取规范代表

R = Z/65536, n=16, 位宽 h=8。
等价关系统: x' - x = B w (mod 65536)。
求所有"结算结果"= (ker A + im B) / im B 的陪集, 每个陪集取最小账页。
回执对每个结算结果各算一份, 数量可能 >1 (规约说明"单份链簿可以产生多份有效回执")。
"""
import hashlib
import itertools
import json
import math

import numpy as np

R = 65536
N = 16
A = np.load('chain_A.npy').astype(np.int64)
B = np.load('chain_B.npy').astype(np.int64)
d = json.load(open('src/数据/链簿.json', encoding='utf-8'))
nonce = bytes.fromhex(d['nonce'])
s = np.array([int(x) % R for x in d['syndrome']], dtype=np.int64)
old = np.array([int(x) for x in d['old']], dtype=np.int64)
h = int(d['width'])
print('h =', h, ' old =', old)


def v2(x):
    x = int(x) % R
    return 99 if x == 0 else (x & -x).bit_length() - 1


def smith2(M, n=N, mod=R):
    """返回 (U, S, V): U M V = diag(S), 用 2-adic 单调消元, 记录变换"""
    Aa = [[int(M[i][j]) % mod for j in range(n)] for i in range(n)]
    U = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    V = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    vals = []
    r = 0
    while r < n:
        best = None
        for i in range(r, n):
            for j in range(r, n):
                v = v2(Aa[i][j])
                if best is None or v < best[0]:
                    best = (v, i, j)
        v, pi, pj = best
        if v >= 99:
            break
        Aa[r], Aa[pi] = Aa[pi], Aa[r]
        U[r], U[pi] = U[pi], U[r]
        for row in Aa:
            row[r], row[pj] = row[pj], row[r]
        for row in V:
            row[r], row[pj] = row[pj], row[r]
        # 消列
        for i in range(r + 1, n):
            if Aa[i][r] % mod:
                g = math.gcd(Aa[i][r], Aa[r][r])
                # 简化: 直接做整除减 (两者 v 关系保证可整除? 不一定)
                q = Aa[i][r] // Aa[r][r] if Aa[r][r] else 0
                if q:
                    for j in range(n):
                        Aa[i][j] = (Aa[i][j] - q * Aa[r][j]) % mod
                        U[i][j] = (U[i][j] - q * U[r][j]) % mod
        for j in range(r + 1, n):
            if Aa[r][j] % mod:
                q = Aa[r][j] // Aa[r][r] if Aa[r][r] else 0
                if q:
                    for i in range(n):
                        Aa[i][j] = (Aa[i][j] - q * Aa[i][r]) % mod
                        V[i][j] = (V[i][j] - q * V[i][r]) % mod
        vals.append(v2(Aa[r][r]))
        r += 1
    S = [[Aa[i][j] for j in range(n)] for i in range(n)]
    return np.array(U), np.array(S), np.array(V), vals


# 直接求解 Ax = s: A 的 mod-2 秩 1 -> 大量解。
# 但 x 还必须满足 x ≡ u + Bv (mod 256) 对某个 v。
kerA = None

# 用逐位提升的方法求 Ax=s 的一个解
def solve_A_x(A, s, mod=R, n=N):
    """返回一个解 x 或 None (逐位提升)"""
    x = [0] * n
    # 在 mod 2^t 上提升
    cur = [[0] * n]
    for t in range(1, 17):
        m2 = 1 << t
        nxt = []
        for xb in cur:
            # 枚举 t-1 位的自由增量: 太贵 -> 只提升一个解
            pass
        break
    return None


# 更实用: 直接解 A x ≡ s (mod 2^16) 的一个特解
# 因为 A 的 SNF 里只有一个奇不变量 + 大量 2 的幂, 用逐行消元
Ab = [[int(A[i][j]) % R for j in range(N)] + [int(s[i]) % R] for i in range(N)]
piv = []
row = 0
order = []
for c in range(N):
    best = None
    for i in range(row, N):
        v = v2(Ab[i][c])
        if best is None or v < best[0]:
            best = (v, i)
    v, pr = best
    if v >= 16:
        continue
    Ab[row], Ab[pr] = Ab[pr], Ab[row]
    order.append((row, c, v))
    # 用 2^v 归一 (mod 2^(16-v) 精度)
    for i in range(N):
        if i == row:
            continue
        g = Ab[i][c] % R
        if g == 0:
            continue
        if g % (1 << v):
            continue
        q = (g // (1 << v))
        # 主元行未必可除, 用 f = Ab[row][c]/2^v 的逆
        m2 = 1 << (16 - v)
        f = (Ab[row][c] // (1 << v)) % m2
        if math.gcd(f, m2) != 1:
            continue
        invf = pow(f, -1, m2)
        # 行归一
        if not getattr(order, 'norm', False):
            pass
    row += 1

print('手工消元不可靠, 改用 SNF 直接构造')
U, S, V, vals = smith2(A)
print('SNF 2-adic valuations:', vals)
np.save('chainA_U.npy', U)
np.save('chainA_S.npy', S)
np.save('chainA_V.npy', V)
