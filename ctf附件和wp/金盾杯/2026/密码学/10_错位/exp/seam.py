"""接缝：Gabidulin 秩度量解码
y_i = F(g_i) + e_i,  F(X) = sum_{j=0}^{21} c_j X^(2^j)
误差 F2-张成维数 15 (误差秩 = 15)。
Lambda 取最高次 lambda_15 = 1。
W = Lambda o F  (次数 < 22+15 = 37)
sum_{d=0}^{36} w_d g_i^(2^d) = sum_{m=0}^{15} lam_m y_i^(2^m)
  => sum_d w_d g^(2^d) + sum_{m<15} lam_m y^(2^m) = y^(2^15)
"""
import json
import sys

sys.path.insert(0, '.')
from gf2_64 import gmul, gpow, frob, f2_span

MASK = (1 << 64) - 1
PB = (1 << 64) | 0x1B


def mul2(a):
    a <<= 1
    if a >> 64:
        a ^= PB
    return a & MASK


def spread(a):
    cols = []
    cur = a
    for _ in range(64):
        cols.append(cur)
        cur = mul2(cur)
    return cols


def transword(cols):
    """out[o] bit b = bit o of cols[b]"""
    out = [0] * 64
    for b in range(64):
        c = cols[b]
        i = 0
        while c:
            if c & 1:
                out[i] |= 1 << b
            c >>= 1
            i += 1
    return out


class GF2Ints:
    def __init__(self, ncols):
        self.n = ncols
        self.piv = {}
        self.bad = False

    def add(self, row):
        low = (1 << self.n) - 1
        while True:
            cand = row & low
            if not cand:
                if (row >> self.n) & 1:
                    self.bad = True
                return
            p = cand.bit_length() - 1
            if p in self.piv:
                row ^= self.piv[p]
            else:
                self.piv[p] = row
                return

    def solve(self):
        n = self.n
        low = (1 << n) - 1
        sol = [0] * n
        for p in sorted(self.piv):
            row = self.piv[p]
            rest = row & low & ~(1 << p)
            v = (row >> n) & 1
            while rest:
                q = rest.bit_length() - 1
                v ^= sol[q]
                rest &= ~(1 << q)
            sol[p] = v
        return sol


def main():
    d = json.load(open('src/数据/接缝.json', encoding='utf-8'))
    probes = d['probes']
    ys = d['readings']
    n = len(probes)
    K = 22
    T = 15
    NW = K + T  # 37
    NL = T      # lam_0..lam_14
    NU = (NW + NL) * 64

    # g_i^(2^d), d=0..36 ; y_i^(2^m), m=0..15
    gp = []
    yp = []
    for i in range(n):
        arr = [probes[i]]
        for _ in range(NW - 1):
            arr.append(gmul(arr[-1], arr[-1]))
        gp.append(arr)
        arr = [ys[i]]
        for _ in range(15):
            arr.append(gmul(arr[-1], arr[-1]))
        yp.append(arr)

    sysm = GF2Ints(NU)
    for i in range(n):
        Wt = [transword(spread(gp[i][dd])) for dd in range(NW)]
        Lt = [transword(spread(yp[i][mm])) for mm in range(NL)]
        rhs = transword(spread(yp[i][15]))
        for o in range(64):
            row = 0
            for dd in range(NW):
                w = Wt[dd][o]
                if w:
                    row |= w << (dd * 64)
            for mm in range(NL):
                w = Lt[mm][o]
                if w:
                    row |= w << ((NW + mm) * 64)
            row |= rhs[o] << NU
            sysm.add(row)
    print('rank', len(sysm.piv), '/', NU, 'bad', sysm.bad)
    if len(sysm.piv) != NU or sysm.bad:
        print('SYSTEM NOT UNIQUE')
    sol = sysm.solve()

    def grp(base, cnt):
        out = []
        for t in range(cnt):
            v = 0
            for b in range(64):
                if sol[base + t * 64 + b]:
                    v |= 1 << b
            out.append(v)
        return out

    w = grp(0, NW)
    lam = grp(NW * 64, NL) + [1]

    # w_d = sum_{m=0}^{min(d,15)} lam_m * c_{d-m}^(2^m)
    lam0inv = gpow(lam[0], (1 << 64) - 2)
    c = [0] * K
    for dd in range(K):
        acc = w[dd]
        for m in range(1, min(dd, T) + 1):
            acc ^= gmul(lam[m], frob(c[dd - m], m))
        c[dd] = gmul(acc, lam0inv)

    errs = []
    for i in range(n):
        s = 0
        for j in range(K):
            s ^= gmul(c[j], frob(probes[i], j))
        errs.append(ys[i] ^ s)
    print('c =', c)
    print('any zero error?', any(e == 0 for e in errs))
    basis = f2_span(errs)
    print('error F2-span dim =', len(basis))

    S = b''.join(x.to_bytes(8, 'big') for x in c)
    print('S =', S.hex())
    print('c0,c1,c2 mod 7 :', c[0] % 7, c[1] % 7, c[2] % 7)

    # Lambda 根检验: Lambda(e_i)=0
    for e in errs[:5]:
        acc = 0
        for m in range(16):
            acc ^= gmul(lam[m], frob(e, m))
        assert acc == 0
    print('Lambda annihilates errors: OK')

    json.dump({'c': [str(x) for x in c], 'S': S.hex(), 'err_rank': len(basis)},
              open('rank_register_out.json', 'w'), indent=1)


main()
