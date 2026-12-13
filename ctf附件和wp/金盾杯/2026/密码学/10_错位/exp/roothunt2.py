"""稳健求根: Cantor-Zassenhaus + 显式 p-1 分解放任"""
import random
import sys

sys.path.insert(0, '.')
from fpoly import (pmul, ptrim, pgcd, pmonic, psub, padd, pdivexact, peval,
                   inv, pmod, ppowmod, pderiv)


def roots_all(f, p, seed=99):
    """返回 f 在 F_p 的全部根 (重数忽略)。要求 f 无平方且完全分裂。"""
    f = pmonic([x % p for x in f], p)
    out = []
    rnd = random.Random(seed)
    stack = [f]
    guard = 0
    while stack:
        g = stack.pop()
        d = len(g) - 1
        if d <= 0:
            continue
        if d == 1:
            out.append((-g[0]) % p)
            continue
        guard += 1
        if guard > 10000:
            raise RuntimeError('cz stuck, deg=%d' % d)
        # 随机线性多项式
        a = rnd.randrange(0, p)
        b = rnd.randrange(1, p)
        h = ppowmod([a, b], (p - 1) // 2, g, p)
        h = psub(h, [1], p)
        gd = pgcd(g, h, p)
        dg = len(gd) - 1
        if 0 < dg < d:
            stack.append(pmonic(gd, p))
            stack.append(pmonic(pdivexact(g, gd, p), p))
        else:
            # 换一个
            stack.append(g)
            # 用一个不同的幂避免死循环
            h = ppowmod([a, b], (p - 1) // 3 if (p - 1) % 3 == 0 else (p - 1) // 2, g, p)
            h = psub(h, [1], p)
            gd2 = pgcd(g, h, p)
            dg2 = len(gd2) - 1
            if 0 < dg2 < d:
                stack.append(pmonic(gd2, p))
                stack.append(pmonic(pdivexact(g, gd2, p), p))
    return out


def factor_degrees(f, p):
    """返回各不可约因子次数列表 (用 x^(p^i) - x 的 gcd)"""
    f = pmonic([x % p for x in f], p)
    degs = []
    x = [0, 1]
    h = x
    rem = f
    i = 1
    while len(rem) - 1 > 0 and i <= len(f):
        h = ppowmod(h, p, rem, p)      # h = x^(p^i) mod rem
        g = pgcd(rem, psub(h, x, p), p)
        dg = len(g) - 1
        if dg > 0:
            cnt = dg // i
            degs.extend([i] * cnt)
            rem = pmonic(pdivexact(rem, g, p), p)
        i += 1
        if i > 200:
            break
    if len(rem) - 1 > 0:
        degs.append(len(rem) - 1)
    return degs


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
        print(tag, 'deg', L)
        print(tag, ' 因子次数分布:', factor_degrees(poly, p))
