import json, time, traceback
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
print('m', m, flush=True)

# standard construction: rows
#  i: n*e_i * (n/B scale)  -> use integer scaling: multiply b-coords by 2^12 = 2^(256-244)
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

t0 = time.time()
try:
    M = Matrix(rows)
    R = M.lll(delta=QQ(3,4))
    print('lll ok in', time.time()-t0, flush=True)
except Exception as e:
    print('ERR', type(e).__name__, e, flush=True)
    traceback.print_exc()
    raise SystemExit
