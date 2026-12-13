"""曲线簿: 幂和序列 P_k = sum a_i^k 的 Berlekamp-Massey 求极小多项式"""
import json
import sys

sys.path.insert(0, '.')
from fpoly import proots_linear, pmonic

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
M0 = [int(x) % p for x in d['moments'][0]]
M1 = [int(x) % p for x in d['moments'][1]]
P = [(-M0[k] - M1[k + 1]) % p for k in range(len(M0) - 1)]
print('P[0..5] =', P[:6], ' len', len(P))


def bm(s, p):
    C = [1]
    B = [1]
    L = 0
    m = 1
    b = 1
    for n in range(len(s)):
        dd = s[n] % p
        for i in range(1, L + 1):
            dd = (dd + C[i] * s[n - i]) % p
        if dd == 0:
            m += 1
        else:
            T = C[:]
            coef = dd * pow(b, p - 2, p) % p
            if len(C) < len(B) + m:
                C += [0] * (len(B) + m - len(C))
            for j in range(len(B)):
                C[j + m] = (C[j + m] - coef * B[j]) % p
            if 2 * L <= n:
                L = n + 1 - L
                B = T
                b = dd
                m = 1
            else:
                m += 1
    return L, C


L, C = bm(P, p)
print('P 序列极小递推阶 =', L)
poly = [C[i] % p for i in range(L + 1)]
print('特征多项式 C(Z) =', poly)

# 检查是否所有根都是单根
roots = proots_linear(poly, p)
print('根个数', len(roots), '互异', len(set(roots)))
print('a_i mod 79 覆盖:', len(set(r % 79 for r in roots)))
mods = sorted(r % 79 for r in roots)
print('mods', mods)
json.dump({'P': [str(x) for x in P], 'L': L, 'poly': [str(x) for x in poly],
           'roots': [str(r) for r in roots]},
          open('curve_bm.json', 'w'))
