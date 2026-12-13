import json, mpmath
from sympy import Matrix, QQ, Poly, Symbol, expand

mpmath.mp.dps = 400
D = r'D:\桌面\信任链崩塌'
b = json.load(open(D + r'\work\boot.bin'))
Nb = int(b['n'], 16); eb = b['e']; Cb = int(b['wrapped_key'], 16)
plow = int(b['partial_factor']['value'], 16)
a = 1 << 288
X = 1 << 224
xs = Symbol('x')
f = a*xs + plow

def attempt(m, t):
    polys = [expand(Nb**(m-i) * f**i) for i in range(m)]
    polys += [expand(xs**j * f**m) for j in range(t)]
    deg = max(Poly(pp, xs).degree() for pp in polys)
    rows = []
    for pp in polys:
        cs = Poly(pp, xs).all_coeffs()[::-1]
        vec = [0]*(deg+1)
        for i, c in enumerate(cs):
            vec[i] = int(c) * (X**i)
        rows.append(vec)
    R = Matrix(rows).lll(delta=QQ(3, 4))
    vectors = R.tolist()
    found = None
    for row in vectors:
        try:
            cf = [mpmath.mpf(c) for c in row]  # polynomial in y=x/X
            rr = mpmath.polyroots(cf[::-1], maxsteps=500, extraprec=400)
        except Exception:
            continue
        for rt in rr:
            if abs(mpmath.im(rt)) > mpmath.mpf('1e-40'):
                continue
            y = mpmath.re(rt)
            if y < 0 or y >= 1:
                continue
            for cand in (int(y*X) - 2, int(y*X) - 1, int(y*X), int(y*X)+1, int(y*X)+2):
                if cand < 0:
                    continue
                p = a*cand + plow
                if p > 1 and Nb % p == 0:
                    found = p
                    break
            if found: break
        if found: break
    return found

for (m, t) in ((2,2),(3,2),(3,3),(4,2),(4,3),(4,4),(5,3),(6,4)):
    p = attempt(m, t)
    print(f'm={m} t={t}:', 'FOUND' if p else 'no', flush=True)
    if p:
        q = Nb // p
        print('bits', p.bit_length(), q.bit_length(), 'valid', p*q == Nb, flush=True)
        d = pow(eb, -1, (p-1)*(q-1))
        msg = pow(Cb, d, Nb)
        mb = msg.to_bytes((msg.bit_length()+7)//8, 'big')
        print('boot key:', mb.hex(), '|', mb, flush=True)
        json.dump({'p': hex(p), 'q': hex(q), 'm': hex(msg)},
                  open(D+r'\work\rsa2.json','w'), indent=1)
        break
