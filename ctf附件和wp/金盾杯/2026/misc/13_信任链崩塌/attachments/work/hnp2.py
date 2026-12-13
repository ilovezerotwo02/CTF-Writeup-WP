import json, hashlib, sys
from fractions import Fraction

D = r'D:\桌面\信任链崩塌'
case = json.load(open(D + r'\src\attachments\case.json', encoding='utf-8'))
n = int(case['n'], 16)
good = json.load(open(D + r'\work\good.json'))
for g in good:
    g['r'] = int(g['r']); g['s'] = int(g['s']); g['h'] = int(g['h'])
    g['u'] = (g['tick'] - 41) * pow(73, -1, 4096) % 4096

B = 1 << 244
g1 = good[0]
r1, s1, h1 = g1['r'], g1['s'], g1['h']

eqs = []
for g in good[1:]:
    ri, si, hi = g['r'], g['s'], g['h']
    rhs = (r1*hi - ri*h1 - r1*si*g['u']*B + ri*s1*g1['u']*B) % n
    ai = r1*si % n
    aj = ri*s1 % n
    ia = pow(ai, -1, n)
    w = aj*ia % n
    c = rhs*ia % n
    eqs.append((w, c))
m = len(eqs)
print('eqs', m)

S = 1 << 12
R = 1
W = 1 << 200
dim = m + 2
rows = []
for i in range(m):
    row = [0]*dim; row[i] = n*S; rows.append(row)
row = [0]*dim
for i, (w, c) in enumerate(eqs): row[i] = w*S
row[m] = R
rows.append(row)
row = [0]*dim
for i, (w, c) in enumerate(eqs): row[i] = c*S   # correct sign
row[m+1] = W
rows.append(row)

def lll_reduce(Bm, delta=Fraction(99,100)):
    Bm = [list(r) for r in Bm]
    nr = len(Bm)
    Bstar = [None]*nr
    mu = [[Fraction(0)]*nr for _ in range(nr)]
    Bn = [Fraction(0)]*nr
    def recompute(k):
        v = [Fraction(x) for x in Bm[k]]
        for j in range(k):
            if Bn[j] == 0:
                mu[k][j] = Fraction(0); continue
            mu[k][j] = sum(Fraction(Bm[k][t])*Bstar[j][t] for t in range(len(v)))/Bn[j]
            if mu[k][j]:
                c = mu[k][j]
                for t in range(len(v)): v[t] -= c*Bstar[j][t]
        Bstar[k] = v
        Bn[k] = sum(x*x for x in v)
    for k in range(nr): recompute(k)
    k = 1
    while k < nr:
        for j in range(k-1, -1, -1):
            q = mu[k][j]
            if abs(q) > Fraction(1, 2):
                r = int(round(q))
                Bm[k] = [a - r*b for a, b in zip(Bm[k], Bm[j])]
                recompute(k)
        if Bn[k] >= (delta - mu[k][k-1]*mu[k][k-1])*Bn[k-1]:
            k += 1
        else:
            Bm[k], Bm[k-1] = Bm[k-1], Bm[k]
            recompute(k-1); recompute(k)
            k = max(k-1, 1)
    return Bm

red = lll_reduce(rows)
print('LLL ok')

def check(b1):
    b1 %= n
    if not (0 <= b1 < B): return -1
    c = 0
    for (w, cc) in eqs:
        v = (w*b1 + cc) % n
        if 0 <= v < B: c += 1
    return c

best = (-1, None)
for v in red:
    for sign in (1, -1):
        if v[m+1] != W*sign: continue
        b1 = v[m]*sign
        for cand in (b1, b1 % n):
            sc = check(cand)
            if sc > best[0]: best = (sc, cand % n)
print('best', best[0], '/', m)

if best[0] >= m - 1:
    b1 = best[1]
    d = ((s1*(g1['u']*B + b1) - h1) * pow(r1, -1, n)) % n
    print('d =', '%064x' % d)
    json.dump({'d': '%064x' % d}, open(D + r'\work\d.json', 'w'))
