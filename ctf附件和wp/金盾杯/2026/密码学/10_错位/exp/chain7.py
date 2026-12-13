"""链簿: 正确解 A x = s (mod 2^16)
2-adic 行最简已保证相容且 16 个主元。逐位 Hensel: 每级解 GF(2) 系统,
但必须携带上一级的"未定"信息 —— 采用 Baum-Steinitz: 逐位提升完整解集。
解集大小 = 2^(sum 每级核维) 可能很大, 但每级核维应递减。
"""
import json

import numpy as np

R = 65536
N = 16
A = np.load('chain_A.npy').astype(object)
B = np.load('chain_B.npy').astype(object)
d = json.load(open('src/数据/链簿.json', encoding='utf-8'))
s = [int(x) % R for x in d['syndrome']]


def solve_gf2_basis(Arows, brows, n=N):
    Aa = [[int(Arows[i][j]) % 2 for j in range(n)] + [int(brows[i]) % 2] for i in range(n)]
    piv = {}
    r = 0
    for c in range(n):
        pr = None
        for i in range(r, n):
            if Aa[i][c] % 2:
                pr = i
                break
        if pr is None:
            continue
        Aa[r], Aa[pr] = Aa[pr], Aa[r]
        for i in range(n):
            if i != r and Aa[i][c] % 2:
                Aa[i] = [(Aa[i][k] - Aa[r][k]) % 2 for k in range(n + 1)]
        piv[c] = r
        r += 1
    for i in range(r, n):
        if all(Aa[i][c] % 2 == 0 for c in range(n)) and Aa[i][n] % 2:
            return None, None
    x = [0] * n
    for c in sorted(piv):
        rw = piv[c]
        x[c] = (Aa[rw][n] + sum(Aa[rw][k] * x[k] for k in range(n))) % 2
    ker = []
    for fc in [c for c in range(n) if c not in piv]:
        v = [0] * n
        v[fc] = 1
        for c in sorted(piv):
            rw = piv[c]
            v[c] = sum(Aa[rw][k] * v[k] for k in range(n)) % 2
        ker.append(v)
    return x, ker


# x 表示成 mod 2^16 的数, 逐级: 已知 x mod 2^t, 求全体 x mod 2^(t+1)
sols = [[0] * N]
for t in range(16):
    mod_t = 1 << t
    mod_n = 1 << (t + 1)
    new = []
    for base in sols:
        Ax = [sum(int(A[i][j]) * base[j] for j in range(N)) % mod_n for i in range(N)]
        b = [(((s[i] % mod_n) - Ax[i]) % mod_n >> t) & 1 for i in range(N)]
        y, ker = solve_gf2_basis(A, b)
        if y is None:
            continue
        # 枚举核内全部增量
        k = len(ker)
        if k > 6:
            k = 6   # 太多了, 记录
        import itertools
        for coef in itertools.product(range(2), repeat=len(ker)):
            yy = [(y[j] + sum(c * kk[j] for c, kk in zip(coef, ker))) % 2 for j in range(N)]
            nb = [(base[j] + (yy[j] << t)) % mod_n for j in range(N)]
            new.append(nb)
    sols = new
    print('t=%2d 解得 %d 个 (mod %d), 核维 %d' % (t, len(sols), mod_n, len(ker)))
    if len(sols) > 20000:
        print('  解太多, 截断')
        sols = sols[:20000]

print('最终解个数', len(sols))
ok = [x for x in sols if all(sum(int(A[i][j]) * x[j] for j in range(N)) % R == s[i] for i in range(N))]
print('验证通过', len(ok))
json.dump({'sols': [[str(v) for v in x] for x in ok[:200]]}, open('chain_sols.json', 'w'))
