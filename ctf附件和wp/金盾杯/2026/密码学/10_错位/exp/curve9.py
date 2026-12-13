"""曲线簿: 由 79 个印痕除子恢复 40 个刻度 x_i

槽位 0..39      : D_i        = (X^2 + s_i X + t_i, v_i)
槽位 40..78     : D_j + D_{j+1}  (j = i-40, 0..38)
求 y = M x mod N。
先由槽位 0..39 得到 D_0..D_39 的 u,v。
再解 D_j + D_{j+1} = 印痕(40+j) 的离散对数关系:
  D_j + D_{j+1} 与印痕相等作为群元素 -> 直接验证候选。
实际上: 印痕是群元素的 Mumford u 分量, v 未给出, 但槽位 0..39 的 u 给出全部 D_i,
它们的 v 由曲线唯一确定 (至多 4 个选择)。槽位 40..78 用于消歧和验证。
"""
import json
import sys

sys.path.insert(0, '.')
from fpoly import inv, peval, pmod, pmul
from jac import (P, add, mul, from_point, v_from_u, reduce_pair, neg, F)

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
Graw = d['G']
Mmat = [[int(x) for x in row] for row in d['matrix']]
imp = json.load(open('curve_imprints.json'))
a = [int(x) for x in imp['a']]
tv = [int(x) for x in imp['t']]
sv = [int(x) for x in imp['s']]
SLOTS = 79
HALF = 40

# G 的 Mumford 对
Gu = [int(x) for x in Graw[0]]
Gv = [int(x) for x in Graw[1]]
G = reduce_pair(Gu, Gv, p)
print('G =', G)

# 槽位 0..39 的印痕除子候选
cands = []
for i in range(HALF):
    u = [tv[i] % p, sv[i] % p, 1]
    vs = v_from_u(u, p)
    if not vs:
        # deg 1 情形
        pass
    cands.append([(u, v) for v in vs])
    print('slot %2d: %d 个 v 候选' % (i, len(vs)))

# 校验: 槽位 40+j 的 u 应等于 D_j + D_{j+1} 的 u
def u_of(pt):
    return pt[0] if pt else [1]


choice = [0] * HALF
for j in range(SLOTS - HALF):
    uj = [tv[HALF + j] % p, sv[HALF + j] % p, 1]
    hit = []
    for ci, c1 in enumerate(cands[j]):
        for c2i, c2 in enumerate(cands[j + 1]):
            s = add(c1, c2, p)
            if s is not None and s[0] == uj:
                hit.append((ci, c2i))
    print('pair %2d: 命中 %d' % (j, len(hit)))
    if len(hit) == 1:
        pass
print('done')
