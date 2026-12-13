import json, hashlib, math
from fractions import Fraction

D = r'D:\桌面\信任链崩塌'
case = json.load(open(D + r'\src\attachments\case.json', encoding='utf-8'))
n = int(case['n'], 16)
good = json.load(open(D + r'\work\good.json'))

for g in good:
    g['r'] = int(g['r']); g['s'] = int(g['s']); g['h'] = int(g['h'])

def tick_to_u(tick):
    return (tick - 41) * pow(73, -1, 4096) % 4096

# sanity: u in [0,4096)
for g in good:
    g['u'] = tick_to_u(g['tick'])

B = 1 << 244

# b_i = w_i*x + c_i mod n , x = b_1
# derive from: r_1 s_i k_i - r_i s_1 k_1 = r_1 h_i - r_i h_1 (mod n)
g1 = good[0]
r1, s1, h1 = g1['r'], g1['s'], g1['h']

eqs = []
for g in good[1:]:
    ri, si, hi = g['r'], g['s'], g['h']
    # r1*si*(ui*B + bi) - ri*s1*(u1*B + b1) = r1*hi - ri*h1  (mod n)
    # r1*si*bi - ri*s1*b1 = r1*hi - ri*h1 - r1*si*ui*B + ri*s1*u1*B
    rhs = (r1*hi - ri*h1 - r1*si*g['u']*B + ri*s1*g1['u']*B) % n
    ai = r1*si % n   # coeff of b_i
    aj = ri*s1 % n   # coeff of b_1
    # ai*bi - aj*b1 = rhs  =>  bi = (rhs + aj*b1) * ai^{-1}
    inv_ai = pow(ai, -1, n)
    w = aj*inv_ai % n
    c = rhs*inv_ai % n
    eqs.append((w, c, g))

m = len(eqs)
print('equations:', m)

# lattice: find x (b_1) with w_i*x + c_i mod n in [0,B)
# scaled embedding, dimension m+2
S = 1 << 12   # scale for b coords so b*S ~ n
R = 1          # scale for x coord
W = 1 << 200   # embedding weight

rows = []
for i in range(m):
    row = [0]*(m+2)
    row[i] = n*S
    rows.append(row)

row = [0]*(m+2)
for i,(w,c,g) in enumerate(eqs):
    row[i] = w*S
row[m] = R
rows.append(row)

row = [0]*(m+2)
for i,(w,c,g) in enumerate(eqs):
    row[i] = -c*S
row[m+1] = W
rows.append(row)

print('lattice dim', len(rows), 'x', len(rows[0]))

def lll(Bm, delta=0.99):
    Bm = [list(map(int, r)) for r in Bm]
    nrows = len(Bm); ncols = len(Bm[0])
    def dot(a,b): return sum(x*y for x,y in zip(a,b))
    def norm2(a): return dot(a,a)
    Bstar = [None]*nrows
    mu = [[Fraction(0)]*nrows for _ in range(nrows)]
    Bnorm = [Fraction(0)]*nrows
    def gso(k):
        Bstar[k] = [Fraction(x) for x in Bm[k]]
        for j in range(k):
            if Bnorm[j] == 0:
                mu[k][j] = Fraction(0); continue
            mu[k][j] = Fraction(dot(Bm[k], [int(v) for v in Bstar[j]]), 1) / Bnorm[j] if False else sum(Fraction(Bm[k][t])*Bstar[j][t] for t in range(ncols))/Bnorm[j]
            for t in range(ncols):
                Bstar[k][t] -= mu[k][j]*Bstar[j][t]
        Bnorm[k] = sum(v*v for v in Bstar[k])
    for k in range(nrows): gso(k)
    k = 1
    it = 0
    while k < nrows:
        it += 1
        if it > 200000:
            print('iter cap'); break
        for j in range(k-1, -1, -1):
            q = mu[k][j]
            if abs(q) > Fraction(1,2):
                r = int(round(float(q)))
                if r:
                    Bm[k] = [a - r*b for a,b in zip(Bm[k], Bm[j])]
                    gso(k)
        if Bnorm[k] >= (Fraction(delta) - mu[k][k-1]**2) * Bnorm[k-1]:
            k += 1
        else:
            Bm[k], Bm[k-1] = Bm[k-1], Bm[k]
            gso(k-1); gso(k)
            k = max(k-1, 1)
    return Bm

red = lll(rows)
print('LLL done')

# examine short vectors with last coord == +-W
def norm2(a): return sum(x*x for x in a)
cands = []
for v in red:
    if abs(v[m+1]) == W:
        sign = 1 if v[m+1] == W else -1
        xr = v[m] * sign
        cands.append((norm2(v), v, xr))
cands.sort(key=lambda t: t[0])
print('candidates:', len(cands))

p_ = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
Qx = int(case['primary_public_key']['x'],16); Qy = int(case['primary_public_key']['y'],16)

def jdouble(P):
    X,Y,Z = P
    if Y==0 or Z==0: return (0,1,0)
    YY=Y*Y%p_; S=4*X*YY%p_; M=3*X*X%p_
    return ((M*M-2*S)%p_, (M*(S-(M*M-2*S)%p_)-8*YY*YY)%p_, 2*Y*Z%p_)
def jadd(P,Q):
    if P[2]==0: return Q
    if Q[2]==0: return P
    X1,Y1,Z1=P; X2,Y2,Z2=Q
    Z1Z1=Z1*Z1%p_; Z2Z2=Z2*Z2%p_
    U1=X1*Z2Z2%p_; U2=X2*Z1Z1%p_
    S1=Y1*Z2*Z2Z2%p_; S2=Y2*Z1*Z1Z1%p_
    if U1==U2:
        if S1!=S2: return (0,1,0)
        return jdouble(P)
    H=(U2-U1)%p_; R=(S2-S1)%p_
    HH=H*H%p_; HHH=H*HH%p_; V=U1*HH%p_
    return ((R*R-HHH-2*V)%p_, (R*(V-(R*R-HHH-2*V)%p_)-S1*HHH)%p_, Z1*Z2*H%p_)
def mul(k,P):
    R=(0,1,0); P=(P[0],P[1],1)
    while k:
        if k&1: R=jadd(R,P)
        P=jdouble(P); k>>=1
    return R
def toaff(P):
    if P[2]==0: return None
    zi=pow(P[2],-1,p_); zi2=zi*zi%p_
    return (P[0]*zi2%p_, P[1]*zi2*zi%p_)

def score(x):
    # x = b_1 ; compute b_i, check in [0,B)
    cnt = 0
    b1 = x % n
    if not (0 <= b1 < B): return -1, None
    for (w,c,g) in eqs:
        bi = (w*b1 + c) % n
        if 0 <= bi < B:
            cnt += 1
    return cnt, b1

best = None
for nv, v, xr in cands[:40]:
    for x in (xr, xr % n, -xr % n):
        sc, b1 = score(x)
        if best is None or sc > best[0]:
            best = (sc, b1)
print('best score', best[0] if best else None, 'of', m)

if best and best[0] >= m-2:
    b1 = best[1]
    d = ((g1['s']*(g1['u']*B + b1) - g1['h']) * pow(g1['r'], -1, n)) % n
    print('d =', hex(d))
    Pub = toaff(mul(d, G))
    print('pub match:', Pub == (Qx, Qy))
    json.dump({'d': hex(d)}, open(D + r'\work\d.json', 'w'))
