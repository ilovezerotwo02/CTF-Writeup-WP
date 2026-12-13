"""曲线簿第一步: 由两列矩读数反解 79 个节点 a_i
moments[0][k] = sum t_i a_i^k,  moments[1][k] = sum s_i a_i^k

关键: sum_k Psi_k * M_k  (Psi 为 B 的根多项式, deg Psi = 40)
      = sum_i t_i Psi(a_i) = 0
=> M * psi = 0 (79x40 核维 1)。
得到 t_i 后, s_i = sum_k psi_k M1[k] / sum_k psi_k M0[k]
(node 反解用公共极小多项式)
"""
import json
import sys

sys.path.insert(0, '.')
from fpoly import (pmul, ptrim, pgcd, pmonic, ppowmod, psub, padd, pdivexact,
                   proots_linear, peval, inv)

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
M0 = [int(x) % p for x in d['moments'][0]]
M1 = [int(x) % p for x in d['moments'][1]]
K = len(M0)
SLOTS = 79
print('p=%d N=%d K=%d' % (p, N, K))

# ---- 求核向量 psi (长度 41, 实际 deg 40) ----
# 方程: sum_{k=0}^{118} M[k] * psi_k = 0, 未知 psi_0..psi_40
def kernel_vec(M, ncols=41):
    rows = []
    for k in range(len(M)):
        coef = [0] * ncols
        coef[k] = M[k]
        rows.append((coef, 0))
    sol, rk = kernel_rowreduce(M, ncols)
    return sol, rk


def kernel_rowreduce(M, ncols):
    # 构造矩阵: 行 = k, 列 = psi 指标
    mat = [[0] * ncols for _ in range(len(M))]
    for k in range(len(M)):
        mat[k][k] = M[k] % p
    # 这个结构太特殊: 对角 => 秩 = 非零个数. 换思路: 直接用伴随结构
    return None, None


# 更好的方法: 我们要求 psi 使 U(psi)=0, 其中 U 是 m_k = <a^k> 的矩.
# 直接用 Padé: 未知 psi_40=1, 方程 k=0..39 线性.
def solve_psi(M, deg=40):
    n = deg
    rows = []
    for k in range(n):          # 用前 40 个 k
        coef = [M[k + j] for j in range(n)]   # psi_0..psi_39
        rows.append((coef, -M[k + n] % p))
    sol, rk = solve_lin(rows, n, p)
    return sol, rk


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


sol, rk = solve_psi(M0, 40)
print('psi 秩', rk, 'sol?', sol is not None)
psi = sol + [1] if sol is not None else None
print('psi 长度', len(psi))
print('psi =', psi)

# 验证矩关系: sum_{k=0}^{40} psi_k * M[k] == 0
for tag, M in (('M0', M0), ('M1', M1)):
    acc = 0
    for k in range(41):
        acc = (acc + psi[k] * M[k]) % p
    print(tag, 'sum psi_k M_k =', acc)
