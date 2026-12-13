"""曲线簿：由 79 个印痕 (t_i, s_i) 解 40 个刻度 x_i

moments[0][k] = sum_i t_i a_i^k  ->  序列 m_k, 满足 m_{k+40} = sum_j c_j m_{k+j}
=> 特征多项式 Psi(Z) = Z^40 - sum_j c_j Z^j，其根集 = {a_i : t_i != 0}
再 t_i = sum_k c_k m_k / sum_k c_k(=Psi 系数) ... 实际用:
  t_i = (sum_{k=0}^{39} psi_k m_k) / (sum_{k=0}^{39} psi_k a_i^k)
s_i 由第二列矩读数同样得到 (同一组节点, 同一 Psi)。
"""
import json
import sys

sys.path.insert(0, '.')
from fpoly import (pmul, ptrim, pgcd, pmonic, psub, padd, pdivexact, peval,
                   inv, pmod, proots_linear, pderiv)

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
M0 = [int(x) % p for x in d['moments'][0]]
M1 = [int(x) % p for x in d['moments'][1]]
K = len(M0)          # 119
SLOTS = 79
HALF = 40
print('p =', p, ' N =', N, ' reads/row =', K)


def solve_lin(rows, ncols, p):
    piv = {}
    for coef, rhs in rows:
        row = [c % p for c in coef] + [rhs % p]
        while True:
            pc = None
            for i in range(ncols):
                if row[i] % p:
                    pc = i
                    break
            if pc is None:
                if row[ncols] % p:
                    return None, len(piv)
                break
            if pc in piv:
                pr = piv[pc]
                f = row[pc]
                row = [(row[i] - f * pr[i]) % p for i in range(ncols + 1)]
            else:
                iv = inv(row[pc], p)
                row = [(x * iv) % p for x in row]
                piv[pc] = row
                break
    sol = [0] * ncols
    for pc in sorted(piv.keys(), reverse=True):
        r = piv[pc]
        v = r[ncols]
        for i in range(pc + 1, ncols):
            v = (v - r[i] * sol[i]) % p
        sol[pc] = v
    return sol, len(piv)


# ---------- 1) 求 Psi ----------
rows = []
for k in range(K - HALF):
    rows.append(([M0[k + j] for j in range(HALF)], -M0[k + HALF] % p))
sol, rk = solve_lin(rows, HALF, p)
print('Psi 系数方程秩', rk, '/', HALF, ' sol?', sol is not None)
psi = sol + [1]            # psi_0..psi_39, psi_40 = 1
acc = 0
for k in range(K - HALF):
    acc = (acc + sum(psi[j] * M0[k + j] for j in range(HALF + 1))) % p
print('矩关系残差:', acc)
# 迹形式：sum_j psi_j m_{k+j} = 0 for all k

# ---------- 2) Psi 的根 = {a_i : t_i != 0} ----------
Psi = psi[:]                # 常数项在先, 首一
print('deg Psi =', len(Psi) - 1)
roots = proots_linear(Psi, p)
print('Psi 根数:', len(roots), ' 互异:', len(set(roots)))
assert len(roots) == HALF and len(set(roots)) == HALF

# ---------- 3) 由根求 t_i ----------
# m_k = sum_{i: t_i!=0} t_i a_i^k
# 解 40x40 Vandermonde
def vand_solve(roots, vals, p):
    n = len(roots)
    rows = []
    for k in range(n):
        rows.append(([pow(r, k, p) for r in roots], vals[k] % p))
    return solve_lin(rows, n, p)


tvals, rk = vand_solve(roots, M0[:HALF], p)
print('Vandermonde 秩', rk, 'sol?', tvals is not None)
print('t 值(部分)', tvals[:8])

# 校验用全部矩
bad = 0
for k in range(K):
    s = sum(t * pow(r, k, p) for t, r in zip(tvals, roots)) % p
    if s != M0[k]:
        bad += 1
print('M0 全 119 项不匹配数:', bad)

s2 = [sum(M1[k] * psi[j] for j in range(HALF)) % p for k in range(0)]
# 解 s_i: 解 40x40 Vandermonde with M1
svals, rk2 = vand_solve(roots, M1[:HALF], p)
print('s 值秩', rk2)
bad1 = 0
for k in range(K):
    s = sum(t * pow(r, k, p) for t, r in zip(svals, roots)) % p
    if s != M1[k]:
        bad1 += 1
print('M1 全 119 项不匹配数:', bad1)

json.dump({'roots': [str(r) for r in roots],
           't': [str(t) for t in tvals],
           's': [str(x) for x in svals]},
          open('curve_nodes.json', 'w'))
print('non-root slots =', SLOTS - HALF)
