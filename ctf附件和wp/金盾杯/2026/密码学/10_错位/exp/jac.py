"""亏格 2 超椭圆曲线 Jac(C), C: Y^2 = X^5 - X  over F_p
Mumford 表示 (u, v): u 首一, deg u <= 2, deg v < deg u, u | (X^5 - X - v^2)
"""
import sys

sys.path.insert(0, '.')
from fpoly import (pmul, ptrim, pgcd, pmonic, ppowmod, psub, padd, pdivexact,
                   peval, inv, pmod, pderiv)

P = 4573363660690383439
FCOEF = [0, -1, 0, 0, 0, 1]  # X^5 - X  (常数项 -1, 一次项 -1*? 注意)

# X^5 - X: 系数 常数=0, x^1=-1, x^5=1
FCOEF = [0, -1, 0, 0, 0, 1]


def F(p=P):
    return [c % p for c in FCOEF]


def sqrt_fp(a, p=P):
    """p = 3 mod 4"""
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
    r = pow(a, (p + 1) // 4, p)
    assert r * r % p == a
    return r


def is_zero(v):
    return v == [0] or (len(v) == 1 and v[0] % P == 0)


def reduce_pair(u, v, p=P):
    """把 (u,v) 化成约化 Mumford 对"""
    u = pmonic([x % p for x in u], p)
    v = pmod([x % p for x in v], u, p)
    guard = 0
    while len(u) - 1 > 2:
        guard += 1
        if guard > 100:
            raise RuntimeError('reduce loop')
        # u' = (f - v^2)/u  (首一), v' = -v mod u'
        num = psub(F(p), pmul(v, v, p), p)
        unew = pdivexact(num, u, p)
        unew = pmonic(unew, p)
        vnew = pmod([(-x) % p for x in v], unew, p)
        u, v = unew, vnew
    if len(u) - 1 == 0:
        return None  # 单位元 (1,0) 视作 None
    v = pmod(v, u, p)
    return (u, v)


def add(Pt1, Pt2, p=P):
    if Pt1 is None:
        return Pt2
    if Pt2 is None:
        return Pt1
    u1, v1 = Pt1
    u2, v2 = Pt2
    d1 = pgcd(u1, u2, p)
    t = padd(v1, v2, p)
    d2 = pgcd(d1, t, p)
    # 求 e1 u1 + e2 u2 + e3 t = d2  (扩展 gcd)
    # 具体: 先求 a1 u1 + a2 u2 = d1, 再 b1 d1 + b2 t = d2
    a1, a2, d1b = xgcd_poly(u1, u2, p)
    b1, b2, d2b = xgcd_poly(d1, t, p)
    d2 = pmonic(d2b, p)
    e1 = pmul(a1, b1, p)
    e2 = pmul(a2, b1, p)
    e3 = b2
    # u = u1 u2 / d2^2
    num = pmul(u1, u2, p)
    den = pmul(d2, d2, p)
    u = pdivexact(num, den, p)
    # v = (e1 u1 v2 + e2 u2 v1 + e3 (v1 v2 + f)) / d2  mod u
    A = pmul(pmul(e1, u1, p), v2, p)
    B = pmul(pmul(e2, u2, p), v1, p)
    C = pmul(e3, padd(pmul(v1, v2, p), F(p), p), p)
    vv = padd(padd(A, B, p), C, p)
    v = pdivexact(vv, d2, p)
    return reduce_pair(u, v, p)


def xgcd_poly(a, b, p):
    """返回 (x, y, g) 使 x*a + y*b = g, g 首一"""
    r0, r1 = ptrim([x % p for x in a], p), ptrim([x % p for x in b], p)
    s0, s1 = [1], [0]
    t0, t1 = [0], [1]
    while not (len(r1) == 1 and r1[0] == 0):
        q = pdivexact(r0, r1, p)
        r0, r1 = r1, psub(r0, pmul(q, r1, p), p)
        s0, s1 = s1, psub(s0, pmul(q, s1, p), p)
        t0, t1 = t1, psub(t0, pmul(q, t1, p), p)
    if r0 == [0]:
        raise ValueError('gcd zero')
    lc = inv(r0[-1], p)
    return ([(x * lc) % p for x in s0], [(x * lc) % p for x in t0],
            [(x * lc) % p for x in r0])


def neg(Pt):
    if Pt is None:
        return None
    u, v = Pt
    return (u, [(-x) % P for x in v])


def mul(k, Pt, p=P):
    if Pt is None:
        return None
    if k < 0:
        return mul(-k, neg(Pt), p)
    r = None
    q = Pt
    while k:
        if k & 1:
            r = add(r, q, p)
        q = add(q, q, p)
        k >>= 1
    return r


def from_point(a, b, p=P):
    """点 (a,b) 对应 (X-a, b)"""
    u = [(-a) % p, 1]
    v = [b % p]
    return (u, v)


def v_from_u(u, p=P):
    """给定 u (deg<=2), 求 v 使 u | f - v^2。返回列表候选 (最多 2 个)。"""
    u = pmonic([x % p for x in u], p)
    du = len(u) - 1
    if du == 0:
        return []
    if du == 1:
        # u = X + u0, 根 = -u0, v = sqrt(f(-u0))
        r = (-u[0]) % p
        fr = peval(F(p), r, p)
        s = sqrt_fp(fr, p)
        if s is None:
            return []
        return [[s % p]]
    # du == 2: u = X^2 + s X + t
    s = u[1] % p
    t = u[0] % p
    fmod = pmod(F(p), u, p)
    while len(fmod) < 2:
        fmod.append(0)
    c0 = fmod[0] % p     # 常数项
    c1 = fmod[1] % p     # 一次项
    # 求 v = v1 X + v0 使 v^2 == c0 + c1 X (mod u)
    #   (i)  v0^2 - t v1^2 = c0
    #   (ii) 2 v0 v1 - s v1^2 = c1
    out = []

    def try_pair(v0, v1):
        cand = [v0 % p, v1 % p]
        vv = pmul(cand, cand, p)
        if is_zero(pmod(psub(F(p), vv, p), u, p)) and cand not in out:
            out.append(cand)

    if c1 % p == 0:
        s0 = sqrt_fp(c0, p)
        if s0 is not None:
            try_pair(s0, 0)
            try_pair(-s0, 0)
    # W = v1^2 :  A W^2 + B W + C = 0
    A = (s * s - 4 * t) % p
    B = (2 * c1 * s - 4 * c0) % p
    C = (c1 * c1) % p
    Ws = []
    if A % p == 0:
        if B % p != 0:
            Ws.append((-C) * inv(B, p) % p)
    else:
        disc = (B * B - 4 * A * C) % p
        sq = sqrt_fp(disc, p)
        if sq is not None:
            i2A = inv(2 * A % p, p)
            for sg in (sq, (-sq) % p):
                Ws.append(((-B + sg) % p) * i2A % p)
    for W in Ws:
        v1 = sqrt_fp(W, p)
        if v1 is None:
            continue
        for s2 in (v1, (-v1) % p):
            if s2 % p == 0:
                continue
            v0 = (c1 + s * W) % p * inv(2 * s2 % p, p) % p
            try_pair(v0, s2)
    return out


if __name__ == '__main__':
    p = P
    f = F(p)
    a, b = 8, 499186762090386615
    print('on curve:', (b * b - peval(f, a, p)) % p == 0)
    H = from_point(a, b, p)
    print('H =', H)
    H2 = add(H, H, p)
    print('2H =', H2)
    H3 = add(H2, H, p)
    print('3H =', H3)
    print('expect 2H u [64,4573363660690383423,1] v [1185860679482712760,3915858963430044741]')
    print('expect 3H u [285711147953696753,1146099487542300596,1] v [127557291869922737,4522959061338044040]')
    N = 2286681830345191720
    O = mul(N, H, p)
    print('N*H == O:', O is None)
    # 由 u 恢复 v
    print('v_from_u(2H.u) =', v_from_u(H2[0], p))
