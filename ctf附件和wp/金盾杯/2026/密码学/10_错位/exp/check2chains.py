"""检查两条链: y 与 N-y, 哪个使 M x = y (mod N) 相容"""
import json
import math

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
n = 40


def v2(x):
    return 99 if x == 0 else (x & -x).bit_length() - 1


def consistent(M, b, k, n):
    mod = 1 << k
    A = [[M[i][j] % mod for j in range(n)] + [b[i] % mod] for i in range(n)]
    piv = []
    row = 0
    for col in range(n):
        best = None
        for r in range(row, n):
            v = v2(A[r][col] % mod)
            if best is None or v < best[0]:
                best = (v, r)
        v, pr = best
        if v >= k:
            continue
        A[row], A[pr] = A[pr], A[row]
        piv.append((row, col, v))
        m2 = 1 << (k - v)
        B = [(A[row][t] // (1 << v)) % m2 for t in range(n + 1)]
        ivf = pow(B[col] % m2, -1, m2)
        B = [(x * ivf) % m2 for x in B]
        A[row] = B
        for r in range(n):
            if r == row:
                continue
            g = A[r][col] % mod
            if g and g % (1 << v) == 0:
                q = (g // (1 << v)) % mod
                A[r] = [(A[r][t] - q * B[t]) % mod for t in range(n + 1)]
        row += 1
    for r in range(row, n):
        if all(A[r][c] % mod == 0 for c in range(n)) and A[r][n] % mod:
            return False
    return True


for tag, b in (('y', ys), ('N-y', [( N - v) % N for v in ys])):
    r8 = consistent(M, b, 3, n)
    ODD = N // 8
    # odd 部分用可逆消元判断
    A = [[M[i][j] % ODD for j in range(n)] + [b[i] % ODD] for i in range(n)]
    piv = []
    row = 0
    for col in range(n):
        pr = None
        for r in range(row, n):
            if math.gcd(A[r][col] % ODD, ODD) == 1:
                pr = r
                break
        if pr is None:
            continue
        A[row], A[pr] = A[pr], A[row]
        iv = pow(A[row][col] % ODD, -1, ODD)
        A[row] = [(x * iv) % ODD for x in A[row]]
        for r in range(n):
            if r != row and A[r][col] % ODD:
                f = A[r][col]
                A[r] = [(A[r][k] - f * A[row][k]) % ODD for k in range(n + 1)]
        piv.append(col)
        row += 1
    okodd = True
    for r in range(row, n):
        if all(A[r][c] % ODD == 0 for c in range(n)) and A[r][n] % ODD:
            okodd = False
    print('%s: mod8 相容=%s  modOdd 相容=%s' % (tag, r8, okodd))
