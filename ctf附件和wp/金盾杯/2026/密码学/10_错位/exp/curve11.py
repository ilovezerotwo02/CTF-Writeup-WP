"""曲线簿: 全候选 (v 有 2 或 4 个) 上的链式一致性搜索

每槽位的点集 = {(u, v) : u | f - v^2, deg v < deg u}
约束: D_j + D_{j+1} 的 u 分量 == 槽位 40+j 的 u
用 BFS 在槽位点集上传播, 并在末端要求 79 个印痕全对。
"""
import json
import sys

sys.path.insert(0, '.')
from jac import v_from_u, add, neg, P, reduce_pair

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
imp = json.load(open('curve_imprints.json'))
tv = [int(x) for x in imp['t']]
sv = [int(x) for x in imp['s']]
HALF, SLOTS = 40, 79

cands = []
for i in range(HALF):
    u = [tv[i] % p, sv[i] % p, 1]
    vs = v_from_u(u, p)
    cands.append([(u, list(v)) for v in vs])
print('候选数', [len(c) for c in cands])

target = [[tv[HALF + j] % p, sv[HALF + j] % p, 1] for j in range(SLOTS - HALF)]

# 前向传播: S[j] = 槽位 j 的可行点集
S = [None] * HALF
S[0] = cands[0][:]
for j in range(SLOTS - HALF):
    nxt = []
    for x in S[j]:
        for y in cands[j + 1]:
            r = add(x, y, p)
            if r is not None and r[0] == target[j]:
                if y not in nxt:
                    nxt.append(y)
    S[j + 1] = nxt
    print('j=%2d -> 槽位 %2d 可行点 %d' % (j, j + 1, len(nxt)))

# 后向再剪: 保证每个可行点都能延续
for j in range(SLOTS - HALF - 1, -1, -1):
    keep = []
    for x in S[j]:
        ok = any((add(x, y, p) is not None and add(x, y, p)[0] == target[j]) for y in S[j + 1])
        if ok:
            keep.append(x)
    S[j] = keep
print('后向剪枝后大小:', [len(s) for s in S])
json.dump({'sizes': [len(s) for s in S]}, open('curve_chain.json', 'w'))
