"""M x = y mod N 的完整解: 用 p-adic 高斯消元求秩与相容性"""
import json
import math

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
n = 40

fac = {2: 3, 5: 1, 7: 1, 19: 1, 41: 1, 43: 1, 59: 1, 73: 1, 79: 1, 83: 1, 89: 1, 97: 1}


def rank_mod_q(M, q, n):
    import copy
    A = [[x % q for x in r] for r in M]
    r = 0
    for c in range(n):
        pr = None
        for i in range(r, n):
            if A[i][c] % q:
                pr = i
                break
        if pr is None:
            continue
        A[r], A[pr] = A[pr], A[r]
        iv = pow(A[r][c] % q, -1, q)
        A[r] = [(x * iv) % q for x in A[r]]
        for i in range(n):
            if i != r and A[i][c] % q:
                f = A[i][c]
                A[i] = [(A[i][k] - f * A[r][k]) % q for k in range(n)]
        r += 1
    return r


for q in fac:
    print('q=%d rank(M)=%d / 40' % (q, rank_mod_q(M, q, n)))
