"""端到端检验: 用合成 imprint 数据走  moments -> P -> Newton 全链路"""
import random
import sys

sys.path.insert(0, '.')
from fpoly import padd, pmul, ptrim, pgcd, inv, peval

p = 4573363660690383439
rnd = random.Random(11)
n = 79
# 真实节点: 满足 a_i mod 79 == i
a = []
for i in range(n):
    k = rnd.randrange(1, (p - 1) // 79 - 1)
    a.append(79 * k + i)
a = [x % p for x in a]
for i in range(n):
    if a[i] == 0:
        a[i] = 79

# 随机 s_i, t_i = -(a^2 + s a)
s = [rnd.randrange(1, p) for _ in range(n)]
t = [(-(a[i] * a[i] + s[i] * a[i])) % p for i in range(n)]

m0 = [sum(t[i] * pow(a[i], k, p) for i in range(n)) % p for k in range(119)]
m1 = [sum(s[i] * pow(a[i], k, p) for i in range(n)) % p for k in range(119)]

P = {}
for k in range(len(m0) - 1):
    P[k + 2] = (-m0[k] - m1[k + 1]) % p
TRUE = [sum(pow(a[i], k, p) for i in range(n)) % p for k in range(120)]
bad = sum(1 for k in range(2, 120) if P[k] != TRUE[k])
print('P 与真值不符项数:', bad)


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
print('gcd deg (expect 1):', len(g) - 1)
if len(g) - 1 == 1:
    u0 = (-g[0]) * inv(g[1], p) % p
    print('p1 ok:', u0 == sum(a) % p)
