"""曲线簿收尾: 解 M x = y (mod N), 求 40 个刻度, 生成回执 K_0"""
import hashlib
import json
import sys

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
# 解 M x = y mod N (N 非素数, 用逐列消元 + 检查)
A = [[M[i][j] % N for j in range(n)] + [ys[i] % N] for i in range(n)]


def inv_mod(a, m):
    import math
    g = math.gcd(a % m, m)
    if g != 1:
        return None
    return pow(a % m, -1, m)


piv_rows = []
row = 0
for col in range(n):
    pr = None
    for r in range(row, n):
        if inv_mod(A[r][col], N) is not None:
            pr = r
            break
    if pr is None:
        continue
    A[row], A[pr] = A[pr], A[row]
    iv = inv_mod(A[row][col], N)
    A[row] = [(x * iv) % N for x in A[row]]
    for r in range(n):
        if r != row and A[r][col] % N:
            f = A[r][col]
            A[r] = [(A[r][k] - f * A[row][k]) % N for k in range(n + 1)]
    piv_rows.append(col)
    row += 1
print('秩', row)
sol = [0] * n
for i, col in enumerate(piv_rows):
    sol[col] = A[i][n] % N
# 校验
chk = all(sum(M[i][j] * sol[j] for j in range(n)) % N == ys[i] % N for i in range(n))
print('M x == y 校验:', chk)
print('x =', sol)
x = sol

# ---- 回执字节 ----
buf = b'CY500/v5/divisor-ledger' + b'\x00'
buf += bytes.fromhex(d['nonce'])
for i in range(40):
    buf += int(x[i] % N).to_bytes(8, 'big')
for i in range(79):
    buf += int(a[i]).to_bytes(8, 'big')
    buf += int(tv[i] % p).to_bytes(8, 'big')
    buf += int(sv[i] % p).to_bytes(8, 'big')
K0 = hashlib.sha256(buf).digest()
print('K_0 =', K0.hex())
json.dump({'x': [str(v) for v in x], 'K0': K0.hex()}, open('curve_out.json', 'w'))

# ---- 独立校准样例 ----
buf = b'CY500/v5/divisor-ledger' + b'\x00'
buf += bytes.fromhex('000102030405060708090a0b0c0d0e0f')
for v in [0, 1, 258, 0x0102030405060708] + [0] * 36:
    buf += v.to_bytes(8, 'big')
for i in range(79):
    buf += (158 + i).to_bytes(8, 'big')
    buf += (1 + i).to_bytes(8, 'big')
    buf += (1 + 2 * i).to_bytes(8, 'big')
cal = hashlib.sha256(buf).hexdigest()
print('校准:', cal)
print('样例应得: b499c43bd3c0b21743479a6d575a9282053aac2d90cd21288d7afbfb5ad5f9e0')
print('校准通过:', cal == 'b499c43bd3c0b21743479a6d575a9282053aac2d90cd21288d7afbfb5ad5f9e0')
