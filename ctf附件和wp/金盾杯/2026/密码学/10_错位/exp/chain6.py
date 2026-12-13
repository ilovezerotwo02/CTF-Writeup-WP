"""快速判定 A x = s (mod 2^16) 是否相容: 2-adic 行消元只看相容性"""
import json

import numpy as np

R = 65536
N = 16
A = np.load('chain_A.npy').astype(object)
B = np.load('chain_B.npy').astype(object)
d = json.load(open('src/数据/链簿.json', encoding='utf-8'))
s = [int(x) % R for x in d['syndrome']]


def v2(x):
    x = int(x) % R
    return 99 if x == 0 else (x & -x).bit_length() - 1


def reduce_aug(M, b, k=16):
    n = len(b)
    mod = 1 << k
    Aa = [[int(M[i][j]) % mod for j in range(n)] + [int(b[i]) % mod] for i in range(n)]
    row = 0
    piv = []
    for c in range(n):
        best = None
        for i in range(row, n):
            v = v2(Aa[i][c])
            if best is None or v < best[0]:
                best = (v, i)
        v, pr = best
        if v >= k:
            continue
        Aa[row], Aa[pr] = Aa[pr], Aa[row]
        piv.append((row, c, v))
        m2 = 1 << (k - v)
        # 用 2^v 归一该行 (mod 2^(k-v))
        inv = pow((Aa[row][c] // (1 << v)) % m2, -1, m2)
        Aa[row] = [((Aa[row][t] // (1 << v)) * inv) % m2 for t in range(n + 1)]
        for i in range(n):
            if i == row:
                continue
            g = Aa[i][c] % mod
            if g and g % (1 << v) == 0:
                q = (g // (1 << v)) % mod
                Aa[i] = [(Aa[i][t] - q * Aa[row][t]) % mod for t in range(n + 1)]
        row += 1
    bad = []
    for i in range(row, n):
        if all(Aa[i][c] % mod == 0 for c in range(n)) and Aa[i][n] % mod:
            bad.append(i)
    return piv, bad, Aa


for tag, M, b in (('A x = s', A, s),
                  ('B x = s', B, s)):
    piv, bad, Aa = reduce_aug(M, b)
    print('%-10s 主元数 %d  不相容行 %s' % (tag, len(piv), bad))
