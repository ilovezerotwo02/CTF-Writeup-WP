import json, mpmath
from sympy import Matrix, QQ, Poly, Symbol, expand, ZZ

mpmath.mp.dps = 200
D = r'D:\桌面\信任链崩塌'
b = json.load(open(D + r'\work\boot.bin'))
Nb = int(b['n'], 16); eb = b['e']; Cb = int(b['wrapped_key'], 16)
plow = int(b['partial_factor']['value'], 16)
a = 1 << 288
X = 1 << 224
xs = Symbol('x')
f = a*xs + plow

def build(m, t):
    polys = [expand(Nb**(m - i) * f**i) for i in range(m)]
    polys += [expand(xs**j * f**m) for j in range(t)]
    deg = max(Poly(pp, xs).degree() for pp in polys)
    rows = []
    for pp in polys:
        cs = Poly(pp, xs).all_coeffs()[::-1]
        vec = [0]*(deg+1)
        for i, c in enumerate(cs):
            vec[i] = int(c) * (X**i)
        rows.append(vec)
    return rows, deg

def try_solve(m, t):
    rows, deg = build(m, t)
    print(f'[m={m} t={t}] dim={len(rows)} deg={deg}', flush=True)
    R = Matrix(rows).lll(delta=QQ(3, 4))
    print('  lll done', flush=True)
    for row in R.tolist():
        cs = []
        okdiv = True
        for i in range(len(row)):
            p_ = X**i
            if i == 0:
                cs.append(row[0])
            else:
                if row[i] % p_ != 0:
                    okdiv = False; break
                cs.append(row[i] // p_)
        if not okdiv:
            continue
        # numeric roots
        try:
            coeffs_f = [mpmath.mpf(c) for c in cs[::-1]]
            roots_ = mpmath.polyroots(coeffs_f, maxsteps=200, extraprec=200)
        except Exception:
            continue
        for rt in roots_:
            if abs(mpmath.im(rt)) > 1e-30:
                continue
            xr = int(mpmath.nint(mpmath.re(rt)))
            for cand in (xr - 1, xr, xr + 1):
                if cand <= 0:
                    continue
                p = a*cand + plow
                if p > 1 and Nb % p == 0:
                    return p
    return None

for (m, t) in ((2, 1), (3, 1), (4, 1)):
    p = try_solve(m, t)
    print('  result p:', 'FOUND' if p else None, flush=True)
    if p:
        q = Nb // p
        print('p bits', p.bit_length(), 'q bits', q.bit_length(), 'valid', p*q == Nb, flush=True)
        d = pow(eb, -1, (p-1)*(q-1))
        msg = pow(Cb, d, Nb)
        mb = msg.to_bytes((msg.bit_length()+7)//8, 'big')
        print('boot wrapped key:', mb.hex(), '|', mb, flush=True)
        json.dump({'p': hex(p), 'q': hex(q), 'm': hex(msg)},
                  open(D + r'\work\rsa2.json', 'w'), indent=1)
        break
