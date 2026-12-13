"""最终解 M x = y mod N 并构造曲线簿回执 K_0"""
import hashlib
import json
import math

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
imp = json.load(open('curve_imprints.json'))
a = [int(x) for x in imp['a']]
tv = [int(x) for x in imp['t']]
sv = [int(x) for x in imp['s']]
n = 40

# --- 先在 mod ODD 上解 (唯一) ---
ODD = N // 8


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
    for r in range(row, n):
        if all(A[r][c] % mod == 0 for c in range(n)) and A[r][n] % mod:
            return None, None, None
    return piv, A, row


piv, A, rk = solve_unit(M, ys, ODD, n)
print('mod ODD 秩', rk)
x_odd = [0] * n
for i, col in enumerate(piv):
    x_odd[col] = A[i][n] % ODD
print('odd 校验:', all(sum(M[i][j] * x_odd[j] for j in range(n)) % ODD == ys[i] % ODD for i in range(n)))

# --- mod 8: 允许非单位主元, 自由变量在 {0..7} 中穷举 ---
def solve_mod2k_best(M, b, k, n):
    mod = 1 << k
    A = [[M[i][j] % mod for j in range(n)] + [b[i] % mod] for i in range(n)]
    piv = []
    row = 0
    for col in range(n):
        best = None
        for r in range(row, n):
            v = A[r][col] % mod
            if v:
                val = (v & -v).bit_length() - 1
                if best is None or val < best[0]:
                    best = (val, r)
        if best is None:
            continue
        v, pr = best
        A[row], A[pr] = A[pr], A[row]
        piv.append((row, col, v))
        f = A[row][col] >> v
        m2 = mod >> v
        ivf = pow(f % m2, -1, m2)
        A[row] = [((x >> v) * ivf) % m2 for x in A[row]]
        for r in range(n):
            if r != row and A[r][col] % mod:
                g = A[r][col]
                if g % (1 << v) == 0:
                    q = (g >> v) % mod
                    A[r] = [(A[r][tt] - q * A[row][tt]) % mod for tt in range(n + 1)]
        row += 1
    return piv, A, row, mod


piv2, A2, rk2, mod2 = solve_mod2k_best(M, ys, 3, n)
free_cols = [c for c in range(n) if c not in [pc[1] for pc in piv2]]
print('mod 8 自由列', free_cols)

# 自由列只有 2 个, 穷举 8^2 = 64
sols8 = []
import itertools
for vals in itertools.product(range(8), repeat=len(free_cols)):
    x = [0] * n
    for c, val in zip(free_cols, vals):
        x[c] = val
    # 回代每个主元行
    ok = True
    for (r, col, v) in reversed(piv2):
        m2 = mod2 >> v
        s = A2[r][n] % m2
        for tt in range(n):
            if tt != col:
                s = (s - A2[r][tt] * x[tt]) % m2
        # A2[r][col] == 1 mod m2
        x[col] = s % m2
        # 但 x[col] 只确定到 mod m2, 需要 x[col] < 8
        # 检查: 所有条件
    if all(sum(M[i][j] * x[j] for j in range(n)) % 8 == ys[i] % 8 for i in range(n)):
        sols8.append(x[:])
print('mod 8 解个数', len(sols8))

# --- CRT 组合, 取 0..N-1 ---
def crt(r1, m1, r2, m2):
    g = math.gcd(m1, m2)
    if (r2 - r1) % g:
        return None
    l = m1 // g * m2
    t = ((r2 - r1) // g * pow(m1 // g, -1, m2 // g)) % (m2 // g)
    return (r1 + m1 * t) % l


final = None
for x8 in sols8:
    x = []
    ok = True
    for j in range(n):
        r = crt(x_odd[j], ODD, x8[j], 8)
        if r is None:
            ok = False
            break
        x.append(r % N)
    if ok and all(sum(M[i][j] * x[j] for j in range(n)) % N == ys[i] for i in range(n)):
        final = x
        break
print('找到解:', final is not None)
if final:
    print('x =', final)
    buf = b'CY500/v5/divisor-ledger' + b'\x00' + bytes.fromhex(d['nonce'])
    for i in range(40):
        buf += int(final[i]).to_bytes(8, 'big')
    for i in range(79):
        buf += int(a[i]).to_bytes(8, 'big')
        buf += int(tv[i] % p).to_bytes(8, 'big')
        buf += int(sv[i] % p).to_bytes(8, 'big')
    K0 = hashlib.sha256(buf).digest()
    print('K_0 =', K0.hex())
    json.dump({'x': [str(v) for v in final], 'K0': K0.hex()}, open('curve_out.json', 'w'))
