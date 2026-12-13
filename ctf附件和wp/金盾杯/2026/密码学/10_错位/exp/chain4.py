"""链簿: 用 2-adic SNF (U A V = diag) 精确解 Ax=s mod 2^16

A 的 SNF 不变量 d_i = 2^{v_i} * odd_i (v_i 写在 chainA_S 里)。
解 x 时用 U,V 变换, 逐分量处理。
"""
import json
import math

import numpy as np

R = 65536
N = 16
A = np.load('chain_A.npy').astype(object)
B = np.load('chain_B.npy').astype(object)
d = json.load(open('src/数据/链簿.json', encoding='utf-8'))
s0 = [int(x) % R for x in d['syndrome']]


def v2(x):
    x = int(x) % R
    return 99 if x == 0 else (x & -x).bit_length() - 1


# 构造 U A V = diag(d)，全程整数域（sympy 太慢，改用自己实现的 2-adic SNF）
n = N
Aa = [[int(A[i][j]) % R for j in range(n)] for i in range(n)]
U = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
V = [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def row_op(i, j, q):
    for k in range(n):
        Aa[i][k] = (Aa[i][k] - q * Aa[j][k]) % R
        U[i][k] = (U[i][k] - q * U[j][k]) % R


def col_op(i, j, q):
    for k in range(n):
        Aa[k][i] = (Aa[k][i] - q * Aa[k][j]) % R
        V[k][i] = (V[k][i] - q * V[k][j]) % R


def row_swap(i, j):
    Aa[i], Aa[j] = Aa[j], Aa[i]
    U[i], U[j] = U[j], U[i]


def col_swap(i, j):
    for r in range(n):
        Aa[r][i], Aa[r][j] = Aa[r][j], Aa[r][i]
        V[r][i], V[r][j] = V[r][j], V[r][i]


pos = 0
steps = 0
while pos < n:
    # 找最小 valuation
    best = None
    for i in range(pos, n):
        for j in range(pos, n):
            v = v2(Aa[i][j])
            if best is None or v < best[0]:
                best = (v, i, j)
    v, pi, pj = best
    if v >= 99:
        break
    row_swap(pos, pi)
    col_swap(pos, pj)
    piv = Aa[pos][pos]
    # 反复消元直到行/列清零
    changed = True
    while changed:
        changed = False
        for i in range(pos + 1, n):
            if Aa[i][pos] % R:
                q = Aa[i][pos] // piv if piv else 0
                if q == 0:
                    q = Aa[i][pos] // piv
                row_op(i, pos, q)
                changed = True
                if Aa[i][pos] % R and v2(Aa[i][pos]) < v2(piv):
                    break
        for j in range(pos + 1, n):
            if Aa[pos][j] % R:
                q = Aa[pos][j] // piv if piv else 0
                col_op(j, pos, q)
                changed = True
        steps += 1
        if steps > 5000:
            break
    # 若还有残留, 用 gcd 组合
    for i in range(pos + 1, n):
        while Aa[i][pos] % R:
            g = math.gcd(Aa[i][pos], piv) if piv else Aa[i][pos]
            # 交换使 piv 变小
            if v2(Aa[i][pos]) < v2(piv):
                row_swap(pos, i)
                piv = Aa[pos][pos]
            else:
                row_op(i, pos, Aa[i][pos] // piv)
    for j in range(pos + 1, n):
        while Aa[pos][j] % R:
            if v2(Aa[pos][j]) < v2(piv):
                col_swap(pos, j)
                piv = Aa[pos][pos]
            else:
                col_op(j, pos, Aa[pos][j] // piv)
    pos += 1

diag = [Aa[i][i] % R for i in range(n)]
print('SNF diag (2-adic):', [(d0, v2(d0)) for d0 in diag])
