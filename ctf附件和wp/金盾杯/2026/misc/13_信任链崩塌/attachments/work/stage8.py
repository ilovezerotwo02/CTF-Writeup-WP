import json
from sympy import Matrix, QQ, Poly, Symbol, expand, roots, ZZ

D = r'D:\桌面\信任链崩塌'
b = json.load(open(D+r'\work\boot.bin'))
Nb = int(b['n'],16); eb = b['e']; Cb = int(b['wrapped_key'],16)
plow = int(b['partial_factor']['value'],16)
a = 1 << 288
X = 1 << 224
xs = Symbol('x')
f = a*xs + plow

def coppersmith(m=4, t=2):
    polys = []
    for i in range(m):
        polys.append(expand(Nb**(m-i) * f**i))
    for j in range(t):
        polys.append(expand(xs**j * f**m))
    deg = 0
    for pp in polys:
        deg = max(deg, Poly(pp, xs).degree())
    rows = []
    for pp in polys:
        P = Poly(pp, xs)
        cs = P.all_coeffs()[::-1]
        vec = [0]*(deg+1)
        for i, c in enumerate(cs):
            vec[i] = int(c) * (X**i)
        rows.append(vec)
    R = Matrix(rows).lll(delta=QQ(3,4))
    out = []
    for row in R.tolist():
        coeffs = [row[i] // (X**i) if row[i] % (X**i) == 0 else None for i in range(len(row))]
        if any(c is None for c in coeffs):
            # try rational reconstruction fallback
            continue
        P = Poly(sum(coeffs[i]*xs**i for i in range(len(coeffs))), xs, domain=ZZ)
        try:
            rr = roots(P, xs)
        except Exception:
            rr = {}
        for k in rr:
            if k.is_integer:
                out.append(int(k))
        if P.eval(X) == 0:
            pass
    return out

for (m, t) in ((3,1),(4,1),(4,2),(5,2)):
    sols = coppersmith(m, t)
    ok = []
    for x0 in sols:
        p = a*x0 + plow
        if p > 1 and Nb % p == 0:
            ok.append(x0)
    print(f'm={m} t={t} roots={sols[:5]} valid={ok}', flush=True)
    if ok:
        x0 = ok[0]
        p = a*x0 + plow
        q = Nb // p
        print('p bits', p.bit_length(), 'q bits', q.bit_length())
        d = pow(eb, -1, (p-1)*(q-1))
        msg = pow(Cb, d, Nb)
        mb = msg.to_bytes((msg.bit_length()+7)//8, 'big')
        print('boot wrapped_key plaintext:', mb.hex(), mb)
        json.dump({'p':hex(p),'q':hex(q),'m':hex(msg)}, open(D+r'\work\rsa2.json','w'), indent=1)
        break
