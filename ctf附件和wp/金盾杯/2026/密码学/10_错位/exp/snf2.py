"""2-adic Smith normal form over Z/2^n  (16x16 int matrices)"""
import numpy as np

N = 16
MOD = 1 << 16


def v2(x):
    x = int(x) % MOD
    if x == 0:
        return 99
    v = 0
    while x % 2 == 0:
        x //= 2
        v += 1
    return v


def smith2(M, n=N, mod=MOD):
    """Return list of v_i (valuation exponents) of the 2-adic SNF."""
    A = [[int(M[i][j]) % mod for j in range(n)] for i in range(n)]
    vals = []
    r = 0
    while r < n:
        # find minimal valuation in submatrix
        best = None
        for i in range(r, n):
            for j in range(r, n):
                v = v2(A[i][j])
                if best is None or v < best[0]:
                    best = (v, i, j)
        v, pi, pj = best
        if v >= 99:
            vals.extend([99] * (n - r))
            break
        A[r], A[pi] = A[pi], A[r]
        for row in A:
            row[r], row[pj] = row[pj], row[r]
        # clear column r below and row r right
        piv = A[r][r]
        for i in range(r + 1, n):
            if A[i][r]:
                t = A[i][r] // piv          # exact since v(A[i][r]) >= v(piv)
                for j in range(r, n):
                    A[i][j] = (A[i][j] - t * A[r][j]) % mod
        for j in range(r + 1, n):
            if A[r][j]:
                t = A[r][j] // piv
                for i in range(r, n):
                    A[i][j] = (A[i][j] - t * A[i][r]) % mod
        vals.append(v2(A[r][r]))
        r += 1
    return vals


def imsize(vals, n=N, mod=MOD):
    bits = 1
    k = mod.bit_length() - 1
    for v in vals:
        bits += k - min(k, v) if v < 99 else 0
    return bits   # log2 |im|


def analyse(A, B, tag):
    vA = smith2(A)
    vB = smith2(B)
    la = imsize(vA)
    lb = imsize(vB)
    kerA = N * 16 - la
    print('[%s] vA=%s' % (tag, vA))
    print('[%s] vB=%s' % (tag, vB))
    print('[%s] log2|im A|=%d  log2|ker A|=%d  log2|im B|=%d  log2|ker B|=%d'
          % (tag, la, kerA, lb, N * 16 - lb))
    print('[%s] log2 #classes = %d' % (tag, kerA - lb))
    return kerA - lb


if __name__ == '__main__':
    import json
    R = 65536

    def parity_bits(buf):
        M = np.zeros((N, N), dtype=np.int64)
        for j in range(256):
            M[j // N, j % N] = (buf[j // 8] >> (j % 8)) & 1
        return M
    d = json.load(open('src/数据/链簿.json', encoding='utf-8'))
    par = bytes.fromhex(d['parity'])
    P1 = parity_bits(par[:32])
    P2 = parity_bits(par[32:64])
    print('P1 ones', int(P1.sum()), 'P2 ones', int(P2.sum()))
    print('P1\n', P1.astype(int))
    print('P2\n', P2.astype(int))
    A = np.load('chain_A.npy')
    B = np.load('chain_B.npy')
    print('A mod2 == P1:', (A % 2 == P1).all(), ' B mod2 == P2:', (B % 2 == P2).all())
    analyse(A, B, 'A=first,B=second')
    analyse(B, A, 'swapped')
