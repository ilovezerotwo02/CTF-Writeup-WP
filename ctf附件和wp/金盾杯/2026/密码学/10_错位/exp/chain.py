"""链簿: chain-register/2
U = X + C Y D X E, V = Y + F X G Y H,  X=A+J, Y=B+K  (all in R = Z/65536)
A,B 未知, 仅知 mod 2 (parity). 按 Hensel 逐位提升。
"""
import hashlib
import json
import sys

import numpy as np

R = 65536
N = 16


def shake(data, n):
    return hashlib.shake_256(data).digest(n)


def m2(M):
    return (M % 2).astype(np.int64)


def mul(*ms):
    out = ms[0]
    for m in ms[1:]:
        out = (out @ m) % R
    return out


class GF2Solve:
    def __init__(self, n):
        self.n = n
        self.piv = {}

    def add(self, row):
        low = (1 << self.n) - 1
        while True:
            c = row & low
            if not c:
                return 0 if not ((row >> self.n) & 1) else -1
            p = c.bit_length() - 1
            if p in self.piv:
                row ^= self.piv[p]
            else:
                self.piv[p] = row
                return 1

    def solve(self):
        n = self.n
        low = (1 << n) - 1
        sol = np.zeros(n, dtype=np.int64)
        for p in sorted(self.piv):
            row = self.piv[p]
            rest = row & low & ~(1 << p)
            v = (row >> n) & 1
            while rest:
                q = rest.bit_length() - 1
                v ^= int(sol[q])
                rest &= ~(1 << q)
            sol[p] = v
        return sol


def main():
    d = json.load(open('src/数据/链簿.json', encoding='utf-8'))
    nonce = bytes.fromhex(d['nonce'])
    par = bytes.fromhex(d['parity'])
    Uobs = np.array(d['observations'][0], dtype=np.int64) % R
    Vobs = np.array(d['observations'][1], dtype=np.int64) % R
    s = np.array(d['syndrome'], dtype=np.int64) % R
    h = d['width']
    old = np.array(d['old'], dtype=np.int64)

    stream = shake(b'YZ5/chain/mixer' + b'\x00' + nonce, 4096)
    vals = [int.from_bytes(stream[2 * i:2 * i + 2], 'big') for i in range(2048)]
    mats = {}
    for idx, name in enumerate('JKCDEFGH'):
        mats[name] = np.array(vals[idx * 256:(idx + 1) * 256], dtype=np.int64).reshape(N, N)
    J, K, C, Dm, E, F, G, H = (mats[x] for x in 'JKCDEFGH')

    def parity_bits(buf):
        M = np.zeros((N, N), dtype=np.int64)
        for j in range(256):
            M[j // N, j % N] = (buf[j // 8] >> (j % 8)) & 1
        return M

    A = parity_bits(par[:32])
    B = parity_bits(par[32:64])
    print('A mod2 rank', np.linalg.matrix_rank(A.astype(float)) if A.any() else 0)

    def resid(A, B):
        X = (A + J) % R
        Y = (B + K) % R
        U = (X + mul(C, Y, Dm, X, E)) % R
        V = (Y + mul(F, X, G, Y, H)) % R
        return (Uobs - U) % R, (Vobs - V) % R

    for k in range(1, 16):
        mod = 1 << (k + 1)
        R1, R2 = resid(A, B)
        assert (R1 % (1 << k) == 0).all() and (R2 % (1 << k) == 0).all(), k
        r1 = ((R1 >> k) & 1)
        r2 = ((R2 >> k) & 1)
        X = ((A + J) % mod) % 2
        Y = ((B + K) % mod) % 2
        C2, D2, E2, F2, G2, H2 = (m2(x) for x in (C, Dm, E, F, G, H))
        # unknown vector: dA (256) then dB (256)
        sysm = GF2Solve(512)
        # linear maps: dR1 = dA + C dB D X E + C Y D dA E
        # precompute terms
        CD = (C2 @ D2) % 2
        GE = None
        # dA appears in: I, and C Y D (.) E  -> CYDE @ dA
        CY = (C2 @ Y) % 2
        CYDE = (CY @ D2 @ E2) % 2
        CYDE = (CY @ (D2 @ E2 % 2)) % 2
        # dB in R1: C (.) D X E -> C D X E
        CDXE = (C2 @ (D2 @ ((X @ E2) % 2))) % 2
        # R2: dX = dA -> F dA G Y H ; dY = dB -> I + F X G dB H
        FXG = (F2 @ (X @ G2 % 2)) % 2
        FXGYH = (FXG @ Y @ H2) % 2
        FXGYH = (FXG @ (Y @ H2 % 2)) % 2
        FGY = (F2 @ (G2 @ Y % 2)) % 2
        FXGH = (F2 @ (X @ G2 % 2)) % 2
        FXGH = (FXGH @ H2) % 2
        for i in range(N):
            for j in range(N):
                e = i * N + j
                # equation for R1[i][j]
                row = 0
                # +dA
                if CYDE[i, j] or (i == i):
                    pass
                # build row bits
                bits = 0
                if True:
                    # I term: dA[i][j]
                    pass
                # dA contributions
                for a in range(N):
                    for b in range(N):
                        v = (1 if (a == i and b == j) else 0) ^ int(CYDE[i, j] and False)
                        # proper: coefficient = I[(i,j),(a,b)] + (C Y D)[i][a] * E[b][j]
                        coef = (1 if (a == i and b == j) else 0)
                        coef ^= int(((CY @ D2)[i, a] * E2[b, j]) % 2)
                        if coef:
                            bits |= 1 << (a * N + b)
                # dB contributions via CDXE: coefficient = C[i][a]*D[a][*]... careful: C dB D X E
                # (C dB D X E)[i][j] = sum_{a,b,c,d} C[i][a] dB[a][b] D[b][c] X[c][d] E[d][j]
                # = sum_{a,b} dB[a][b] * ( C[i][a] * (D X E)[b][j] )
                DXE = (D2 @ (X @ E2 % 2)) % 2
                for a in range(N):
                    ca = C2[i, a]
                    for b in range(N):
                        coef = int((ca * DXE[b, j]) % 2)
                        if coef:
                            bits |= 1 << (256 + a * N + b)
                row = bits | (int(r1[i, j]) << 512)
                st = sysm.add(row)
                # equation for R2[i][j]
                bits = 0
                # dA via FXGYH : (F dA (G Y H))[i][j] = sum_{a,b} dA[a][b] * F[i][a] * (G Y H)[b][j]
                GYH = (G2 @ (Y @ H2 % 2)) % 2
                for a in range(N):
                    fa = F2[i, a]
                    for b in range(N):
                        coef = int((fa * GYH[b, j]) % 2)
                        if coef:
                            bits |= 1 << (a * N + b)
                # dB: I + F X G dB H -> (F X G)[i][a] * H[b][j]
                FXGm = (F2 @ (X @ G2 % 2)) % 2
                for a in range(N):
                    fxg = FXGm[i, a]
                    for b in range(N):
                        coef = int((fxg * H2[b, j]) % 2)
                        coef ^= (1 if (a == i and b == j) else 0)
                        if coef:
                            bits |= 1 << (256 + a * N + b)
                row = bits | (int(r2[i, j]) << 512)
                st = sysm.add(row)
        if len(sysm.piv) != 512:
            print('level', k, 'rank', len(sysm.piv))
        sol = sysm.solve()
        dA = sol[:256].reshape(N, N)
        dB = sol[256:].reshape(N, N)
        A = (A + (dA << k)) % R
        B = (B + (dB << k)) % R
        R1n, R2n = resid(A, B)
        print('level', k, 'resid bits ok:', (R1n % (1 << (k + 1)) == 0).all(),
              (R2n % (1 << (k + 1)) == 0).all())

    R1, R2 = resid(A, B)
    print('final residual zero:', (R1 == 0).all(), (R2 == 0).all())
    print('AB mod 65536 all zero:', ((A @ B) % R == 0).all())
    np.save('chain_A.npy', A)
    np.save('chain_B.npy', B)
    print('A='); print(A)
    print('B='); print(B)
    print('old', old, 'syndrome', s)


main()
