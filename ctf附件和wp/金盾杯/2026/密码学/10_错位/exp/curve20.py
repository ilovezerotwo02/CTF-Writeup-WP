"""曲线簿: 枚举 M x = y (mod N) 的全部解

分级提升:
  x = x0 + 2 a0 + 4 b0 (mod 8)
  - x0 解 mod 2
  - a0 解 M a ≡ (y - M x0)/2 (mod 2)
  - b0 解 M b ≡ (y - M x0 - 2 M a0)/4 (mod 2)
每一级解集 = 特解 + 2 维核 (4 个), 共 64 个 mod-8 解。
mod ODD 部分唯一 (秩 40)。
CRT 得到 64 个候选 x, 进而 64 个候选 K_0。
"""
import hashlib
import itertools
import json
import math

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
imp = json.load(open('curve_imprints.json'))
ai = [int(x) for x in imp['a']]
tv = [int(x) for x in imp['t']]
sv = [int(x) for x in imp['s']]
n = 40
ODD = N // 8


def solve_mod2(Mmat, bvec, n):
    """解 M x ≡ b (mod 2): 返回 (特解, 核基列表) 或 None"""
    A = [[Mmat[i][j] % 2 for j in range(n)] + [bvec[i] % 2] for i in range(n)]
    piv = {}
    r = 0
    for c in range(n):
        pr = None
        for i in range(r, n):
            if A[i][c] % 2:
                pr = i
                break
        if pr is None:
            continue
        A[r], A[pr] = A[pr], A[r]
        for i in range(n):
            if i != r and A[i][c] % 2:
                A[i] = [(A[i][k] - A[r][k]) % 2 for k in range(n + 1)]
        piv[c] = r
        r += 1
    for i in range(r, n):
        if all(A[i][c] % 2 == 0 for c in range(n)) and A[i][n] % 2:
            return None
    free = [c for c in range(n) if c not in piv]
    x0 = [0] * n
    for c, rw in piv.items():
        x0[c] = (A[rw][n] + sum(A[rw][k] * x0[k] for k in range(n))) % 2
    ker = []
    for fc in free:
        v = [0] * n
        v[fc] = 1
        for c, rw in piv.items():
            v[c] = sum(A[rw][k] * v[k] for k in range(n)) % 2
        ker.append(v)
    return x0, ker


def matvec(vals):
    return [sum(M[i][j] * vals[j] for j in range(n)) for i in range(n)]


def all_mod8_solutions():
    """返回全部 64 个 mod-8 解"""
    x0, ker = solve_mod2(M, ys, n)
    print('mod2 特解 + 核维', len(ker))
    # 枚举 x0 + ker 组合 -> mod2 全部解 (4 个)
    level2 = []
    for coef in itertools.product(range(2), repeat=len(ker)):
        x = [(x0[i] + sum(c * k[i] for c, k in zip(coef, ker))) % 2 for i in range(n)]
        level2.append(x)
    print('mod2 解数', len(level2))

    # 提升 mod 4
    level4 = []
    for x2 in level2:
        mv = matvec(x2)
        r = [((ys[i] - mv[i]) % 8) // 2 for i in range(n)]  # (y - Mx)/2 mod 4
        rb = [v % 2 for v in r]
        sol = solve_mod2(M, rb, n)
        if sol is None:
            continue
        a0, ker2 = sol
        for coef in itertools.product(range(2), repeat=len(ker2)):
            a = [(a0[i] + sum(c * k[i] for c, k in zip(coef, ker2))) % 2 for i in range(n)]
            x4 = [(x2[i] + 2 * a[i]) % 4 for i in range(n)]
            if x4 not in level4:
                level4.append(x4)
    print('mod4 解数', len(level4))

    # 提升 mod 8
    level8 = []
    for x4 in level4:
        mv = matvec(x4)
        r = [((ys[i] - mv[i]) % 8) // 4 for i in range(n)]
        rb = [v % 2 for v in r]
        sol = solve_mod2(M, rb, n)
        if sol is None:
            continue
        b0, ker3 = sol
        for coef in itertools.product(range(2), repeat=len(ker3)):
            b = [(b0[i] + sum(c * k[i] for c, k in zip(coef, ker3))) % 2 for i in range(n)]
            x8 = [(x4[i] + 4 * b[i]) % 8 for i in range(n)]
            if x8 not in level8:
                level8.append(x8)
    print('mod8 解数', len(level8))
    # 校验
    good = [x for x in level8 if all(matvec(x)[i] % 8 == ys[i] % 8 for i in range(n))]
    print('mod8 真解', len(good))
    return good


# mod ODD 唯一解
def solve_unit(M, b, mod, n):
    A = [[M[i][j] % mod for j in range(n)] + [b[i] % mod] for i in range(n)]
    piv = []
    row = 0
    for col in range(n):
        pr = None
        for r in range(row, n):
            if math.gcd(A[r][col] % mod, mod) == 1:
                pr = r
                break
        if pr is None:
            continue
        A[row], A[pr] = A[pr], A[row]
        iv = pow(A[row][col] % mod, -1, mod)
        A[row] = [(x * iv) % mod for x in A[row]]
        for r in range(n):
            if r != row and A[r][col] % mod:
                f = A[r][col]
                A[r] = [(A[r][k] - f * A[row][k]) % mod for k in range(n + 1)]
        piv.append(col)
        row += 1
    assert row == n
    x = [0] * n
    for i, c in enumerate(piv):
        x[c] = A[i][n] % mod
    return x


x_odd = solve_unit(M, ys, ODD, n)
assert all(sum(M[i][j] * x_odd[j] for j in range(n)) % ODD == ys[i] % ODD for i in range(n))
print('odd 唯一解 ok')

xs8 = all_mod8_solutions()

# CRT
def crt(r1, m1, r2, m2):
    g = math.gcd(m1, m2)
    l = m1 // g * m2
    inv = pow((m1 // g) % (m2 // g), -1, m2 // g) if (m2 // g) > 1 else 0
    t = ((r2 - r1) // g * inv) % (m2 // g) if (m2 // g) > 1 else 0
    return (r1 + m1 * t) % l


cands = []
for x8 in xs8:
    x = [crt(x_odd[j], ODD, x8[j], 8) for j in range(n)]
    if all(sum(M[i][j] * x[j] for j in range(n)) % N == ys[i] for i in range(n)):
        cands.append(x)
print('mod N 候选解数', len(cands))

K0s = []
for x in cands:
    buf = b'CY500/v5/divisor-ledger' + b'\x00' + bytes.fromhex(d['nonce'])
    for i in range(40):
        buf += int(x[i]).to_bytes(8, 'big')
    for i in range(79):
        buf += int(ai[i]).to_bytes(8, 'big')
        buf += int(tv[i] % p).to_bytes(8, 'big')
        buf += int(sv[i] % p).to_bytes(8, 'big')
    K0s.append(hashlib.sha256(buf).hexdigest())
print('K_0 候选数', len(set(K0s)))
for k in sorted(set(K0s)):
    print(' ', k)
json.dump({'xs': [[str(v) for v in x] for x in cands], 'K0s': sorted(set(K0s))},
          open('curve_cands.json', 'w'))
