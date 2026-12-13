import mpmath, random
from sympy import Matrix, QQ, Poly, Symbol, expand, nextprime

mpmath.mp.dps = 300
xs = Symbol('x')

def coppersmith_low_bits(N, plow, kbits, X, verbose=False):
    """p = plow + 2^kbits * x0,  |x0| < X,  p | N,  p >= N^0.5"""
    a = 1 << kbits
    inv = pow(a, -1, N)
    c = plow * inv % N          # monic: f(x) = x + c, root x0 = (p-plow)*inv(a) mod p
    f = xs + c
    deg = 1
    best = None
    for m, t in ((2, 1), (3, 2), (4, 2), (4, 3), (5, 3), (6, 4), (7, 4)):
        polys = [expand(N**(m - i) * f**i) for i in range(m + 1)]
        polys += [expand(xs**j * f**m) for j in range(1, t + 1)]
        dmax = max(Poly(pp, xs).degree() for pp in polys)
        rows = []
        for pp in polys:
            cs = Poly(pp, xs).all_coeffs()[::-1]
            vec = [0] * (dmax + 1)
            for i, cf in enumerate(cs):
                vec[i] = int(cf) * (X ** i)
            rows.append(vec)
        R = Matrix(rows).lll(delta=QQ(999, 1000))
        for row in R.tolist():
            # polynomial in y = x/X
            try:
                cf = [mpmath.mpf(v) for v in row]
                rr = mpmath.polyroots(cf[::-1], maxsteps=1000, extraprec=600)
            except Exception:
                continue
            for rt in rr:
                if abs(mpmath.im(rt)) > mpmath.mpf('1e-30'):
                    continue
                y = mpmath.re(rt)
                base = int(y * X)
                for cand in range(base - 3, base + 4):
                    if cand < 0:
                        continue
                    p = a * cand + plow
                    if p > 1 and N % p == 0 and p != 1:
                        return p, (m, t)
        if verbose:
            print('  tried', m, t, flush=True)
    return None, None

# --- self test on synthetic data ---
random.seed(7)
def gen(bits, kbits):
    while True:
        p = nextprime(random.getrandbits(bits) | (1 << (bits - 1)))
        q = nextprime(random.getrandbits(bits) | (1 << (bits - 1)))
        if p == q: continue
        N = p * q
        plow = p & ((1 << kbits) - 1)
        # unknown bits = bits - kbits, need X = 2^(bits-kbits) < N^0.25 = 2^bits
        return N, p, q, plow

for bits, kbits in ((256, 128), (256, 144), (512, 288)):
    N, p, q, plow = gen(bits, kbits)
    X = 1 << (bits - kbits)
    got, par = coppersmith_low_bits(N, plow, kbits, X)
    print(f'test bits={bits} known={kbits} -> {"OK" if got == p else "FAIL"} params={par}', flush=True)
