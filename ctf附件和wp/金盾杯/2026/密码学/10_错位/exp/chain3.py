"""链簿: A 在 mod 16 已满秩 => Ax=s mod 65536 有唯一解
写成 A = A_odd + 2^k * ..., 用牛顿迭代 (Hensel 提升逆) 解 x = A^{-1} s。
"""
import hashlib
import json
import math

import numpy as np

R = 65536
N = 16
A = np.load('chain_A.npy').astype(np.int64)
B = np.load('chain_B.npy').astype(np.int64)
d = json.load(open('src/数据/链簿.json', encoding='utf-8'))
nonce = bytes.fromhex(d['nonce'])
s = np.array([int(x) % R for x in d['syndrome']], dtype=np.int64)
old = np.array([int(x) for x in d['old']], dtype=np.int64)
h = int(d['width'])


def inv_mod_mat(Amat, mod):
    """高斯消元求 Amat^{-1} mod `mod` (mod 为 2 的幂, 需主元可逆)"""
    n = Amat.shape[0]
    M = [[int(Amat[i][j]) % mod for j in range(n)] + [1 if i == j else 0 for j in range(n)]
         for i in range(n)]
    for c in range(n):
        pr = None
        for i in range(c, n):
            if math.gcd(M[i][c] % mod, mod) == 1:
                pr = i
                break
        if pr is None:
            raise ValueError('singular at col %d mod %d' % (c, mod))
        M[c], M[pr] = M[pr], M[c]
        iv = pow(M[c][c] % mod, -1, mod)
        M[c] = [(x * iv) % mod for x in M[c]]
        for i in range(n):
            if i != c and M[i][c] % mod:
                f = M[i][c]
                M[i] = [(M[i][k] - f * M[c][k]) % mod for k in range(2 * n)]
    return [[M[i][n + j] % mod for j in range(n)] for i in range(n)]


# 在 mod 16 上可逆 -> 用牛顿提升到 mod 65536
Ainv = inv_mod_mat(A, 16)
cur = 16
while cur < R:
    nxt = cur * cur
    if nxt > R:
        nxt = R
    # X_{new} = X (2 I - A X)
    AX = [[sum(A[i][k] * Ainv[k][j] for k in range(N)) % nxt for j in range(N)] for i in range(N)]
    T = [[((2 if i == j else 0) - AX[i][j]) % nxt for j in range(N)] for i in range(N)]
    Ainv = [[sum(Ainv[i][k] * T[k][j] for k in range(N)) % nxt for j in range(N)]
            for i in range(N)]
    cur = nxt
    print('lifted to mod', cur)

Ainv = np.array(Ainv, dtype=np.int64)
chk = (A @ Ainv) % R
print('A A^{-1} == I mod 65536:', (chk == np.eye(N, dtype=np.int64)).all())

x = (Ainv @ s) % R
print('A x == s:', ((A @ x) % R == s).all())
print('x =', x)

# 约束 x ≡ u + B v (mod 2^h)? 只需存在 v: 检查 (x - u) 是否在 im B mod 256
# 这里 x 唯一, 所以等价类也唯一: 规范账页 = x (可再减 B w 到最小代表)
def canonical(x, B, mod=R):
    best = [int(v) for v in x]
    cur = best[:]
    # 用 B 的列在 mod 65536 上做格约化求最小代表: B 满秩 => 商空间平凡
    return best


canon = [int(v) for v in x]
print('canonical page =', canon)

# 回执
buf = b'CY500/v5/chain-roll' + b'\x00' + nonce
for Mx in (A, B):
    for i in range(N):
        for j in range(N):
            buf += int(Mx[i][j] % R).to_bytes(2, 'big')
for v in canon:
    buf += int(v % R).to_bytes(2, 'big')
K1 = hashlib.sha256(buf).digest()
print('K_1 =', K1.hex())

buf2 = b'CY500/v5/divisor-ledger'  # 占位
json.dump({'x': [str(int(v)) for v in x], 'K1': K1.hex()}, open('chain_out.json', 'w'))
