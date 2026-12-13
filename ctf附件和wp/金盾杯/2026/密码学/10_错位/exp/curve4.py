"""曲线簿: 两列矩读数共享节点 -> 单一代数递推 R(Z), deg 79

m0_k = sum t_i a_i^k,  m1_k = sum s_i a_i^k
两列都满足 prod(Z-a_i) 对应的 79 阶递推。
k = 79..118, 两列各 40 式 -> 80 式解 79 个未知系数 (c_79 = 1)。
"""
import json
import sys

sys.path.insert(0, '.')
from fpoly import proots_linear, pmonic, inv

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
M0 = [int(x) % p for x in d['moments'][0]]
M1 = [int(x) % p for x in d['moments'][1]]
K = len(M0)
L = 79
print('p=%d N=%d K=%d L=%d' % (p, N, K, L))

rows = []
for k in range(L, K):
    for Mv in (M0, M1):
        rows.append(([Mv[k - j] for j in range(L)], -Mv[k] % p))


def solve_lin(rows, ncols, p):
    piv = {}
    nc = ncols
    for coef, rhs in rows:
        row = [c % p for c in coef] + [rhs % p]
        while True:
            pc = None
            for i in range(nc):
                if row[i] % p:
                    pc = i
                    break
            if pc is None:
                if row[nc] % p:
                    return None, len(piv)
                break
            if pc in piv:
                pr = piv[pc]
                f = row[pc]
                row = [(row[i] - f * pr[i]) % p for i in range(nc + 1)]
            else:
                iv = inv(row[pc], p)
                row = [(x * iv) % p for x in row]
                piv[pc] = row
                break
    sol = [0] * nc
    for pc in sorted(piv.keys(), reverse=True):
        r = piv[pc]
        v = r[nc]
        for i in range(pc + 1, nc):
            v = (v - r[i] * sol[i]) % p
        sol[pc] = v
    return sol, len(piv)


sol, rk = solve_lin(rows, L, p)
print('方程 %d, 秩 %d / %d, 有解: %s' % (len(rows), rk, L, sol is not None))
if sol is None:
    raise SystemExit('递推不一致')
# c_0..c_78, c_79 = 1 ;  m_k + sum_{j=0}^{78} c_j m_{k-1-? } ...
# 定义: m_k = sum_{j=0}^{L-1} sol[j] * m_{k-1-j}? 统一按行构造: rhs = -m_k, coef[j]=m_{k-j}
# => m_k + sum_j sol[j] m_{k-j} = 0,  R(Z)=Z^L + sum_j sol[j] Z^(L-j)
R = [0] * (L + 1)
R[L] = 1
for j in range(L):
    R[L - 1 - j] = sol[j] % p
print('R 首项', R[L], '常数', R[0])

# 验证 119 项
bad0 = bad1 = 0
for k in range(L, K):
    s0 = sum(R[i] * M0[k - (L - i)] for i in range(L + 1)) % p if False else None
for Mv in (M0, M1):
    for k in range(L, K):
        acc = Mv[k]
        for j in range(L):
            acc = (acc + sol[j] * Mv[k - j]) % p
        if acc:
            if Mv is M0:
                bad0 += 1
            else:
                bad1 += 1
print('递推残差: M0 坏%d  M1 坏%d' % (bad0, bad1))

roots = proots_linear(R, p)
print('根数', len(roots))
if len(roots) != L:
    print('根数不足', len(roots))
mods = sorted(r % 79 for r in roots)
print('a_i mod 79 覆盖', len(set(mods)))
print('mods', mods[:20])
json.dump({'R': [str(x) for x in R], 'roots': [str(r) for r in roots]},
          open('curve_R.json', 'w'))
