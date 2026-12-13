"""F_p 多项式与线性代数工具"""
import random


def inv(a, p):
    return pow(a % p, p - 2, p)


# ---------- 一元多项式, 列表常数项在先 ----------
def ptrim(a, p):
    while len(a) > 1 and a[-1] % p == 0:
        a.pop()
    return a


def pmod(a, m, p):
    a = [x % p for x in a]
    m = ptrim([x % p for x in m], p)
    dm = len(m) - 1
    inv_lc = inv(m[-1], p)
    while len(a) - 1 >= dm and not (len(a) == 1 and a[0] == 0):
        if len(a) - 1 < dm:
            break
        sh = len(a) - 1 - dm
        c = a[-1] * inv_lc % p
        if c:
            for i in range(dm + 1):
                a[sh + i] = (a[sh + i] - c * m[i]) % p
        a.pop()
        if not a:
            a = [0]
            break
        while len(a) > 1 and a[-1] == 0:
            a.pop()
    return a if a else [0]


def pmul(a, b, p):
    if a == [0] or b == [0]:
        return [0]
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    r[i + j] = (r[i + j] + x * y) % p
    return ptrim(r, p)


def padd(a, b, p):
    n = max(len(a), len(b))
    r = [0] * n
    for i in range(n):
        r[i] = ((a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)) % p
    return ptrim(r, p)


def psub(a, b, p):
    n = max(len(a), len(b))
    r = [0] * n
    for i in range(n):
        r[i] = ((a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0)) % p
    return ptrim(r, p)


def pmonic(a, p):
    a = [x % p for x in a]
    ptrim(a, p)
    if a == [0]:
        return [0]
    c = inv(a[-1], p)
    return [(x * c) % p for x in a]


def pgcd(a, b, p):
    a = ptrim([x % p for x in a], p)
    b = ptrim([x % p for x in b], p)
    if b == [0]:
        return pmonic(a if a != [0] else [0], p)
    if a == [0]:
        return pmonic(b, p)
    while b != [0]:
        a, b = b, pmod(a, b, p)
        ptrim(a, p)
        ptrim(b, p)
    return pmonic(a, p)


def ppowmod(base, e, m, p):
    r = [1]
    base = pmod(base, m, p)
    while e:
        if e & 1:
            r = pmod(pmul(r, base, p), m, p)
        base = pmod(pmul(base, base, p), m, p)
        e >>= 1
    return r


def pderiv(a, p):
    return ptrim([(i * a[i]) % p for i in range(1, len(a))] or [0], p)


def peval(a, x, p):
    r = 0
    for c in reversed(a):
        r = (r * x + c) % p
    return r


def proots_linear(A, p):
    """A = prod (Z - r_i), 全部一次因子, 互异。用 Cantor-Zassenhaus 求全部根。"""
    A = pmonic(A, p)
    roots = []
    stack = [A]
    rnd = random.Random(12345)
    while stack:
        f = stack.pop()
        if len(f) - 1 <= 0:
            continue
        if len(f) - 1 == 1:
            roots.append((-f[0]) % p)
            continue
        while True:
            c = rnd.randrange(p)
            # h = (Z+c)^((p-1)/2)
            h = ppowmod([c % p, 1], (p - 1) // 2, f, p)
            h = psub(h, [1], p)
            g = pgcd(f, h, p)
            if 0 < len(g) - 1 < len(f) - 1:
                q = pdivexact(f, g, p)
                stack.append(g)
                stack.append(q)
                break
    return roots


def pdivexact(a, b, p):
    a = [x % p for x in a]
    ptrim(a, p)
    b = ptrim([x % p for x in b], p)
    q = [0] * max(1, len(a) - len(b) + 1)
    inv_lc = inv(b[-1], p)
    rem = a[:]
    while len(rem) >= len(b) and not (len(rem) == 1 and rem[0] == 0):
        sh = len(rem) - len(b)
        c = rem[-1] * inv_lc % p
        q[sh] = c
        for i in range(len(b)):
            rem[sh + i] = (rem[sh + i] - c * b[i]) % p
        rem.pop()
        while len(rem) > 1 and rem[-1] == 0:
            rem.pop()
    return ptrim(q, p)


# ---------- 线性方程组 mod p ----------
def solve_linear(rows, ncols, p):
    """rows: list of (coeffs list len ncols, rhs). 返回解列表或 None, 同时返回秩"""
    piv = {}   # col -> row (with rhs at index ncols)
    for coef, rhs in rows:
        row = [c % p for c in coef] + [rhs % p]
        while True:
            pc = None
            for i in range(ncols):
                if row[i] % p:
                    pc = i
                    break
            if pc is None:
                if row[ncols] % p:
                    return None, len(piv)
                break
            if pc in piv:
                pr = piv[pc]
                f = row[pc]
                row = [(row[i] - f * pr[i]) % p for i in range(ncols + 1)]
            else:
                # 归一化
                iv = inv(row[pc], p)
                row = [(x * iv) % p for x in row]
                piv[pc] = row
                break
    sol = [0] * ncols
    for pc in sorted(piv.keys(), reverse=True):
        r = piv[pc]
        v = r[ncols]
        for i in range(pc + 1, ncols):
            v = (v - r[i] * sol[i]) % p
        sol[pc] = v
    return sol, len(piv)
