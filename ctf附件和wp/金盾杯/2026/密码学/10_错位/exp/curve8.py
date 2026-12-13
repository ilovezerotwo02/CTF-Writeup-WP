"""曲线簿: 由 a_i 反解 t_i, s_i; 由印痕恢复 D_i; 解 40 个刻度 x_i"""
import json
import sys

sys.path.insert(0, '.')
from fpoly import inv, peval, pmod, pmul, ptrim
from jac import (P as PP, add, mul, from_point, v_from_u, reduce_pair, neg,
                 sqrt_fp, F)

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
M0 = [int(x) % p for x in d['moments'][0]]
M1 = [int(x) % p for x in d['moments'][1]]
roots = [int(x) for x in json.load(open('curve_roots.json'))['roots']]
SLOTS = 79
assert len(roots) == SLOTS

# 槽位 i 的节点 = mod 79 == i 的那个根
a = [None] * SLOTS
for r in roots:
    a[r % 79] = r
assert all(x is not None for x in a)
print('节点 a_i 就位; a_0=%d' % a[0])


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


# ---- t_i, s_i: 119 个矩读数 / 79 个未知 -> 超定可解 ----
rows0 = [([pow(a[i], k, p) for i in range(SLOTS)], M0[k]) for k in range(len(M0))]
rows1 = [([pow(a[i], k, p) for i in range(SLOTS)], M1[k]) for k in range(len(M1))]
tval, rk0 = solve_lin(rows0, SLOTS, p)
sval, rk1 = solve_lin(rows1, SLOTS, p)
print('t 秩', rk0, ' s 秩', rk1)
assert tval is not None and sval is not None

# 验证: 印痕必须满足 a^2 + s a + t = 0
bad = 0
for i in range(SLOTS):
    if (a[i] * a[i] + sval[i] * a[i] + tval[i]) % p != 0:
        bad += 1
print('印痕关系 a^2+sa+t=0 违例数:', bad)

# 规范代表元 0 <= c < p
tval = [x % p for x in tval]
sval = [x % p for x in sval]
print('t,s 范围 ok:', all(0 <= x < p for x in tval + sval))
json.dump({'a': [str(x) for x in a], 't': [str(x) for x in tval],
           's': [str(x) for x in sval]}, open('curve_imprints.json', 'w'))
print('t_0..4', tval[:5])
print('s_0..4', sval[:5])
