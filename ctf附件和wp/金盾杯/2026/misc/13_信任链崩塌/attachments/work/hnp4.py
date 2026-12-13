import json
from sympy import Matrix, QQ

D = r'D:\桌面\信任链崩塌'
case = json.load(open(D + r'\src\attachments\case.json', encoding='utf-8'))
n = int(case['n'], 16)
good = json.load(open(D + r'\work\good.json'))
for g in good:
    g['r'] = int(g['r']); g['s'] = int(g['s']); g['h'] = int(g['h'])
    g['u'] = (g['tick'] - 41) * pow(73, -1, 4096) % 4096
B = 1 << 244
g1 = good[0]; r1, s1, h1 = g1['r'], g1['s'], g1['h']
eqs = []
for g in good[1:]:
    ri, si, hi = g['r'], g['s'], g['h']
    rhs = (r1*hi - ri*h1 - r1*si*g['u']*B + ri*s1*g1['u']*B) % n
    ia = pow(r1*si % n, -1, n)
    eqs.append(((ri*s1 % n)*ia % n, rhs*ia % n))
m = len(eqs)

S = 1 << 12
dim = m + 2
rows = []
for i in range(m):
    row = [0]*dim; row[i] = n*S; rows.append(row)
row = [0]*dim
for i,(w,c) in enumerate(eqs): row[i] = w*S
row[m] = 1
rows.append(row)
row = [0]*dim
for i,(w,c) in enumerate(eqs): row[i] = c*S
row[m+1] = 1 << 256
rows.append(row)

R = Matrix(rows).lll(delta=QQ(3,4))
vecs = R.tolist()
print('reduced', len(vecs))

def check(b1):
    b1 %= n
    if not (0 <= b1 < B): return -1
    return sum(1 for (w,c) in eqs if 0 <= (w*b1+c) % n < B)

best = (-1, None)
Wv = 1 << 256
for v in vecs:
    for sign in (1, -1):
        if v[m+1] != Wv*sign: continue
        b1 = v[m]*sign
        for cand in (b1, b1 % n, (-b1) % n):
            sc = check(cand)
            if sc > best[0]: best = (sc, cand % n)
print('best', best[0], '/', m)

# whole-row heuristics: also try x from combos of two rows
if best[0] <= m//2:
    print('trying pairwise combos')
    for i in range(len(vecs)):
        for j in range(i+1, len(vecs)):
            a = vecs[i]; b = vecs[j]
            if a[m+1] == 0 or b[m+1] == 0: continue
            # solve a[m+1]*x1 + b[m+1]*x2 == Wv
            for t in (-1, 0, 1):
                pass
    print('skip')

if best[0] >= m - 2:
    b1 = best[1]
    d = ((s1*(g1['u']*B + b1) - h1) * pow(r1, -1, n)) % n
    print('d = %064x' % d)
    json.dump({'d': '%064x' % d}, open(D+r'\work\d.json','w'), indent=1)
