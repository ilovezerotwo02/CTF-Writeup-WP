"""曲线簿: 两列矩读数共享节点 -> 79 阶递推 R(Z) = prod(Z - a_i)
m_k = sum_{j=1}^{79} c_j m_{k-j}   (k >= 79)
两列各 40 式 = 80 式解 79 个 c_j。
"""
import json
import sys

sys.path.insert(0, '.')
from fpoly import pmonic, inv
from roothunt2 import roots_all

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
M0 = [int(x) % p for x in d['moments'][0]]
M1 = [int(x) % p for x in d['moments'][1]]
K = len(M0)
L = 79

rows = []
for k in range(L, K):
    for Mv in (M0, M1):
        rows.append(([Mv[k - j] for j in range(1, L + 1)], Mv[k]))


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


sol, rk = solve_lin(rows, L, p)
print('方程 %d  秩 %d/%d  有解 %s' % (len(rows), rk, L, sol is not None))
if sol is None:
    raise SystemExit('无解')
# m_k = sum_{j=1..L} sol[j-1] m_{k-j}  =>  Z^L - c1 Z^{L-1} - ... - c_L
R = [0] * (L + 1)
R[L] = 1
for j in range(1, L + 1):
    R[L - j] = (-sol[j - 1]) % p

bad = 0
for Mv in (M0, M1):
    for k in range(L, K):
        acc = Mv[k]
        for j in range(1, L + 1):
            acc = (acc - sol[j - 1] * Mv[k - j]) % p
        if acc:
            bad += 1
print('递推残差计数', bad)
print('R 非零系数个数', sum(1 for x in R if x))

roots = roots_all(R, p)
print('根数', len(roots), '互异', len(set(roots)))
if len(roots) == L:
    mods = sorted(r % 79 for r in roots)
    print('a_i mod 79 覆盖', len(set(mods)), mods[:10])
json.dump({'R': [str(x) for x in R], 'roots': [str(r) for r in roots]},
          open('curve_R2.json', 'w'))
