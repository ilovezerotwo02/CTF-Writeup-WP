"""曲线簿 —— 幂和 + Newton 恒等式

u_i(X) = X^2 + s_i X + t_i,  a_i 为其根 =>  t_i = -(a_i^2 + s_i a_i)
m0_k = sum t_i a_i^k = -(P_{k+2} + m1_{k+1}),  P_k = sum a_i^k
=> P_{k+2} = -m0_k - m1_{k+1}

R(Z) = prod_i (Z - a_i) = Z^79 - e1 Z^78 + e2 Z^77 - ... - e79
Newton: p_k - e1 p_{k-1} + e2 p_{k-2} - ... + (-1)^(k-1) e_{k-1} p_1
        + (-1)^k k e_k = 0   (1 <= k <= 79)
        p_k - e1 p_{k-1} + ... + (-1)^79 e79 p_{k-79} = 0   (k > 79)
p_1 = sum a_i 未知, 其它 p_k 已知。
"""
import json
import sys

sys.path.insert(0, '.')
from fpoly import (pmul, padd, psub, ptrim, pgcd, pmonic, inv,
                   proots_linear, peval)

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
M0 = [int(x) % p for x in d['moments'][0]]
M1 = [int(x) % p for x in d['moments'][1]]
M = 79

P = {}
for k in range(len(M0) - 1):
    P[k + 2] = (-M0[k] - M1[k + 1]) % p
P[1] = None          # 未知 (多项式变量 u)
print('已知 p_2..p_%d' % max(P))


def pval(k):
    """返回 p_k 的多项式表示"""
    if k == 1:
        return [0, 1]
    return [P[k]]


e = [None] * (M + 1)
e[0] = [1]
for k in range(1, M + 1):
    # p_k - e1 p_{k-1} + e2 p_{k-2} - ... + (-1)^(k-1) e_{k-1} p_1 + (-1)^k k e_k = 0
    acc = pval(k)
    for j in range(1, k):
        c = (-1) ** j
        acc = padd(acc, pmul([x * c % p for x in e[j]], pval(k - j), p), p)
    # acc + (-1)^k k e_k = 0
    coef = ((-1) ** k * k) % p
    e[k] = [(-x) * inv(coef, p) % p for x in acc]
    ptrim(e[k], p)
print('e_%d 次数 %d' % (M, len(e[M]) - 1))

eqs = []
for k in range(M + 1, max(P) + 1):
    acc = pval(k)
    for j in range(1, M + 1):
        if k - j < 1:
            continue
        c = (-1) ** j
        acc = padd(acc, pmul([x * c % p for x in e[j]], pval(k - j), p), p)
    eqs.append(acc)
print('方程数', len(eqs), '次数集合', sorted(set(len(x) - 1 for x in eqs)))

g = eqs[0]
for x in eqs[1:]:
    g = pgcd(g, x, p)
print('gcd 次数', len(g) - 1)
if len(g) - 1 != 1:
    print('gcd =', g[:10])
    raise SystemExit('非一次')

u0 = (-g[0]) * inv(g[1], p) % p
print('p_1 = P_1 =', u0)

E = [peval(e[k], u0, p) for k in range(M + 1)]
R = [0] * (M + 1)
for k in range(M + 1):
    R[M - k] = (E[k] * ((-1) ** k)) % p
R[M] = 1
roots = proots_linear(R, p)
print('根数', len(roots), '互异', len(set(roots)))
print('全非零:', all(r % p for r in roots))
print('a_i mod 79 == i (排序后):', sorted(r % 79 for r in roots) == list(range(M)))
print('首个根', roots[:5])
json.dump({'roots': [str(r) for r in roots]}, open('curve_roots.json', 'w'))
