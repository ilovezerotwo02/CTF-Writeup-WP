"""快速自检: Newton 恒等式反解 p_1 的正确性 (合成数据)"""
import random
import sys

sys.path.insert(0, '.')
from fpoly import padd, pmul, ptrim, pgcd, inv, peval

p = 4573363660690383439
rnd = random.Random(7)
n = 79
roots = rnd.sample(range(1, 1000000), n)
P = {}
for k in range(2, 120):
    P[k] = sum(pow(a, k, p) for a in roots) % p
TRUE_P1 = sum(roots) % p


def pval(k):
    return [0, 1] if k == 1 else [P[k]]


e = [None] * (n + 1)
e[0] = [1]
for k in range(1, n + 1):
    acc = [x % p for x in pval(k)]
    for j in range(1, k):
        acc = padd(acc, pmul([(x * ((-1) ** j)) % p for x in e[j]], pval(k - j), p), p)
    coef = ((-1) ** k * k) % p
    e[k] = [(-x % p) * inv(coef, p) % p for x in acc]
    ptrim(e[k], p)

eqs = []
for k in range(n + 1, 120):
    acc = [x % p for x in pval(k)]
    for j in range(1, n + 1):
        if k - j < 1:
            continue
        acc = padd(acc, pmul([(x * ((-1) ** j)) % p for x in e[j]], pval(k - j), p), p)
    eqs.append(acc)

g = eqs[0]
for x in eqs[1:]:
    g = pgcd(g, x, p)
print('gcd deg', len(g) - 1)
if len(g) - 1 == 1:
    u0 = (-g[0]) * inv(g[1], p) % p
    print('u0 == true', u0 == TRUE_P1)
else:
    print('FAIL', g[:5])
    # 逐个求根
    for x in eqs:
        print('eq deg', len(x) - 1, 'eval at true', peval(x, TRUE_P1, p))
        break
