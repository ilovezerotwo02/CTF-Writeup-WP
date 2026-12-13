import json, math
from sympy import isprime
D = r'D:\桌面\信任链崩塌'
b = json.load(open(D+r'\work\boot.bin'))
Nb = int(b['n'],16); eb = b['e']; Cb = int(b['wrapped_key'],16)
plow = int(b['partial_factor']['value'],16)
print('N bits', Nb.bit_length(), 'kg', b['partial_factor']['known_low_bits'])
print('p mod 2^288 check:', plow < (1<<288))

# Coppersmith: p = plow + 2^288 * x, x < 2^224
# f(x) = (plow + 2^288 x) mod p divides N  => f has small root mod p
# use univariate Coppersmith with X = 2^224
a = 1 << 288
X = 1 << 224

def coppersmith_poly(f_coeffs, N, X, beta=0.5, mm=None):
    # f_coeffs: list low->high, monic-ish; use simple Howgrave-Graham for degree 1
    pass

# Since degree 1: p = a*x + plow. Simply x0 = (p - plow)/a. Use lattice:
# We search x < 2^224 with gcd(N, a*x+plow) > 1.
# Howgrave-Graham degree-1: build lattice on f(x)=a x + plow mod N
from sympy import Matrix, QQ

def small_root_linear(a, b0, N, X, m=3, t=1):
    # f(x) = a x + b0, find x0 < X with f(x0) == 0 mod (some divisor of N >= N^beta)
    # classic construction
    dim = m + t
    rows = []
    # f(x)^i * N^(m-1-i) for i in 0..m-1 ; x^j * f(x)^m
    # build polynomial coefficient matrix then substitute x -> X*x
    from sympy import Poly, Symbol, expand
    xs = Symbol('x')
    f = a*xs + b0
    polys = []
    for i in range(m):
        polys.append(expand(f**i * N**(m-i)))
    for j in range(t):
        polys.append(expand(xs**j * f**m))
    deg = max(Poly(pp, xs).degree() for pp in polys)
    M = []
    for pp in polys:
        P = Poly(pp, xs)
        cs = P.all_coeffs()[::-1]
        vec = [0]*(deg+1)
        for i,c in enumerate(cs):
            vec[i] = int(c) * (X**i)
        M.append(vec)
    from sympy import Matrix as SM
    R = SM(M).lll(delta=QQ(3,4))
    xsols = set()
    for row in R.tolist():
        P = Poly(sum(row[i]*xs**i for i in range(len(row))), xs)
        for r in P.real_roots() if False else []:
            pass
        from sympy import roots
        try:
            rr = roots(P, xs)
        except Exception:
            rr = {}
        for k, mult in rr.items():
            if k.is_integer:
                xsols.add(int(k))
    return xsols

sols = small_root_linear(a, plow, Nb, X, m=3, t=1)
print('roots', sols)
