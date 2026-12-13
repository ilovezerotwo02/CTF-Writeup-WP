"""稳健求根: 先取无平方部分, 再 Cantor-Zassenhaus"""
import random
import sys

sys.path.insert(0, '.')
from fpoly import (pmul, ptrim, pgcd, pmonic, psub, padd, pdivexact, peval,
                   inv, pmod, ppowmod, pderiv)


def sqrt_mod(a, p):
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
    if p % 4 == 3:
        return pow(a, (p + 1) // 4, p)
    # Tonelli-Shanks
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, b * b % p, t * b * b % p, r * b % p
    return r


def squarefree_part(f, p):
    f = pmonic([x % p for x in f], p)
    g = pgcd(f, pderiv(f, p), p)
    if len(g) - 1 == 0:
        return f
    return pmonic(pdivexact(f, g, p), p)


def roots(f, p, tries=60):
    f = squarefree_part(f, p)
    d = len(f) - 1
    if d <= 0:
        return []
    out = []
    stack = [f]
    rnd = random.Random(2024)
    while stack:
        g = stack.pop()
        dg = len(g) - 1
        if dg <= 0:
            continue
        if dg == 1:
            out.append((-g[0]) % p)
            continue
        found = False
        for _ in range(tries):
            c = rnd.randrange(1, p)
            h = ppowmod([c, 1], (p - 1) // 2, g, p)
            h = psub(h, [1], p)
            if len(h) - 1 == 0:
                continue
            dd = pgcd(g, h, p)
            if 0 < len(dd) - 1 < dg:
                q = pdivexact(g, dd, p)
                stack.append(pmonic(dd, p))
                stack.append(pmonic(q, p))
                found = True
                break
        if not found:
            # 可能是不可约二次及以上
            out.append(None)
            stack.append(g)
            break
    return out


if __name__ == '__main__':
    import json
    d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
    p = int(d['p'])
    M0 = [int(x) % p for x in d['moments'][0]]
    M1 = [int(x) % p for x in d['moments'][1]]

    def bm(s, p):
        C = [1]
        B = [1]
        L = 0
        m = 1
        b = 1
        for n in range(len(s)):
            dd = s[n] % p
            for i in range(1, L + 1):
                dd = (dd + C[i] * s[n - i]) % p
            if dd == 0:
                m += 1
            else:
                T = C[:]
                coef = dd * pow(b, p - 2, p) % p
                if len(C) < len(B) + m:
                    C += [0] * (len(B) + m - len(C))
                for j in range(len(B)):
                    C[j + m] = (C[j + m] - coef * B[j]) % p
                if 2 * L <= n:
                    L = n + 1 - L
                    B = T
                    b = dd
                    m = 1
                else:
                    m += 1
        return L, C

    for tag, S in (('M0', M0), ('M1', M1)):
        L, C = bm(S, p)
        poly = [C[i] % p for i in range(L + 1)]
        rs = roots(poly, p)
        print(tag, 'order', L, 'roots', len(rs), 'distinct',
              len(set(r for r in rs if r is not None)))
        if None in rs:
            print(tag, '含不可约因子')
        else:
            mods = sorted(r % 79 for r in rs)
            print(tag, 'slot idx:', mods)
        uL, uPoly = tag, poly
        globals()['poly_' + tag] = poly
