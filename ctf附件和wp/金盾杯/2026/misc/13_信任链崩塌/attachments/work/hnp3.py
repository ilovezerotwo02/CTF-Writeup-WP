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
g1 = good[0]
r1, s1, h1 = g1['r'], g1['s'], g1['h']
eqs = []
for g in good[1:]:
    ri, si, hi = g['r'], g['s'], g['h']
    rhs = (r1*hi - ri*h1 - r1*si*g['u']*B + ri*s1*g1['u']*B) % n
    ai = r1*si % n; aj = ri*s1 % n
    ia = pow(ai, -1, n)
    eqs.append((aj*ia % n, rhs*ia % n))
m = len(eqs)

# lattice trick: rows
# i: n*S*e_i   (i=0..m-1)
# row m: w_i*S ... | R
# row m+1: c_i*S ... | 0 | W
S = 1 << 12
R = 1
W = 1
dim = m + 2
rows = []
for i in range(m):
    row = [0]*dim; row[i] = n*S; rows.append(row)
row = [0]*dim
for i,(w,c) in enumerate(eqs): row[i] = w*S
row[m] = R
rows.append(row)
row = [0]*dim
for i,(w,c) in enumerate(eqs): row[i] = c*S
row[m+1] = W
rows.append(row)

M = Matrix(rows)
print('LLL on', M.shape)
R_ = M.lll(delta=QQ(99,100))
print('done')

def check(b1):
    b1 %= n
    if not (0 <= b1 < B): return -1
    return sum(1 for (w,cc) in eqs if 0 <= (w*b1+cc) % n < B)

best = (-1, None)
for r_ in R_.tolist():
    for sign in (1,-1):
        if r_[m+1] != W*sign: continue
        b1 = r_[m]*sign
        for cand in (b1, b1 % n):
            sc = check(cand)
            if sc > best[0]: best = (sc, cand % n)
print('best', best[0], '/', m)
if best[0] > m//2:
    b1 = best[1]
    d = ((s1*(g1['u']*B + b1) - h1) * pow(r1,-1,n)) % n
    print('d =', '%064x' % d)
    json.dump({'d': '%064x' % d}, open(D+r'\work\d.json','w'))
