"""曲线簿: 由 D_i 求刻度 y_i (对 G 的离散对数), 再解 x = M^{-1} y mod N

M 是 40x40 整数矩阵, 需要 mod N 可逆 (或解线性同余)。
若 M 不可逆, 用 Smith 标准形 / 直接高斯消元 mod N。
"""
import json
import sys

sys.path.insert(0, '.')
from jac import v_from_u, add, neg, P, mul, reduce_pair

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
Mmat = [[int(x) for x in row] for row in d['matrix']]
imp = json.load(open('curve_imprints.json'))
tv = [int(x) for x in imp['t']]
sv = [int(x) for x in imp['s']]
Gu = [int(x) for x in d['G'][0]]
Gv = [int(x) for x in d['G'][1]]
G = reduce_pair(Gu, Gv, p)

cands = []
for i in range(40):
    u = [tv[i] % p, sv[i] % p, 1]
    cands.append([(u, list(v)) for v in v_from_u(u, p)])

# 每槽位有 2 或 4 个点。真正的符号由 D_j+D_{j+1} 约束 + 后端确定。
# 先用 DP 选出可行链 (curve11 已证明: 结构固定, 全局 beta = -alpha)。
target = [[tv[40 + j] % p, sv[40 + j] % p, 1] for j in range(39)]


def chain_search():
    S = [None] * 40
    S[0] = cands[0][:]
    for j in range(39):
        nxt = []
        for x in S[j]:
            for y in cands[j + 1]:
                r = add(x, y, p)
                if r is not None and r[0] == target[j]:
                    if y not in nxt:
                        nxt.append(y)
        S[j + 1] = nxt
    return S


S = chain_search()
print('前进后各槽可行点数', set(len(x) for x in S))
chain = [S[i][0] for i in range(40)]
# 验证整链
bad = 0
for j in range(39):
    r = add(chain[j], chain[j + 1], p)
    if r is None or r[0] != target[j]:
        bad += 1
print('链违例', bad)

# 离散对数: BSGS, 群阶 N ~ 2.3e18 -> sqrt ~ 1.5e9, 太大。改用通用方法?
# 先检查 D_i 是否落在由 G 生成的小阶子群? 若不是, 说明 D_i = y_i G 且 y_i 大,
# 必须用 Pohlig-Hellman: N 分解 = 2^3*5*7*19*41*43*59*73*79*83*89*97
import sympy
fac = sympy.factorint(N)
print('N 分解', fac)
json.dump({'fac': {str(k): v for k, v in fac.items()}},
          open('curve_order.json', 'w'))
print('最大素因子', max(fac))
