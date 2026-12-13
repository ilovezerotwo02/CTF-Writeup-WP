"""曲线簿: R 一定不等于 prod(Z-a_i) —— 因为 m_k 序列兼容更小的递推。
真正做法: R = prod(Z-a_i) 的一次因子可直接用 CZ 从 R 中抽全部一次因子;
然后每个槽位 i 的候选根 = {r : r mod 79 == i}，多候选时由印痕约束 (u_i | f - v_i^2) 与
群元素关系消歧。
这里先抽出全部一次根并统计。
"""
import json
import sys

sys.path.insert(0, '.')
from fpoly import (pgcd, pmonic, psub, pdivexact, inv, pmod, ppowmod, pderiv,
                   peval, pmul, ptrim)

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
R = [int(x) % p for x in json.load(open('curve_R2.json'))['R']]
R = pmonic(R, p)
print('deg R', len(R) - 1)

# 抽一次因子: gcd(R, Z^p - Z)
x = [0, 1]
h = ppowmod(x, p, R, p)     # Z^p mod R
lin = pgcd(R, psub(h, x, p), p)
print('一次因子部分 deg', len(lin) - 1)

from roothunt2 import roots_all
rs = roots_all(lin, p)
print('线性根数', len(rs), '互异', len(set(rs)))
assert all(peval(R, r, p) == 0 for r in rs)

byi = {}
for r in rs:
    byi.setdefault(r % 79, []).append(r)
missing = [i for i in range(79) if i not in byi]
print('缺槽位', missing)
print('多候选槽位数', sum(1 for v in byi.values() if len(v) > 1))
print('总候选', len(rs))
json.dump({'lin_roots': [str(r) for r in rs]}, open('curve_linroots.json', 'w'))
