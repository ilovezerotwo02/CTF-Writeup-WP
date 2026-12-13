"""曲线簿: 用相邻和约束确定 D_0..D_39 的符号, 再解刻度

D_j + D_{j+1} = E_j (槽位 40+j 揭示的 u 分量)
每个 D_i 有 2 个候选 (互为相反数)。
枚举不可能 (2^40), 所以逐对处理 + 贪心:
实际每对 (D_j, D_{j+1}) 满足 u(D_j + D_{j+1}) = u_j。对 j=0..38 各得一组可行对。
直接 BFS 传播: 状态 = D_0 的两个候选, 每次给 D_{j+1} 的两个候选, 检查约束。
2^40 太大, 但每步至多 2 种选择且互相独立?? 不独立, 需链式传播:
  已知 D_j 的符号 sj, D_{j+1} 的符号必须使 u(D_j+D_{j+1}) = 目标 u。每个 j 有解集。
用 DP: 每步只有 2 个状态 (D_{j+1} 的两个符号), 转移合法性由约束决定。
"""
import json
import sys

sys.path.insert(0, '.')
from jac import add, mul, reduce_pair, neg, P

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
p = int(d['p'])
N = int(d['order'])
imp = json.load(open('curve_imprints.json'))
tv = [int(x) for x in imp['t']]
sv = [int(x) for x in imp['s']]
from jac import v_from_u
HALF = 40
SLOTS = 79

cands = []
for i in range(HALF):
    u = [tv[i] % p, sv[i] % p, 1]
    vs = sorted(v_from_u(u, p))
    cands.append([(u, v) for v in vs])
    assert len(vs) == 2 or len(vs) == 4

# 去重: (u,v) 与 (u,-v) 是同一点的正负
pts = []
for i in range(HALF):
    u = [tv[i] % p, sv[i] % p, 1]
    vs = v_from_u(u, p)
    if not vs:
        raise SystemExit('slot %d 无 v' % i)
    vmin = min(vs, key=lambda x: x[0])
    pts.append((u, list(vmin)))
print('代表点已取, 每个槽位唯一')

# 目标 u
target = [[tv[HALF + j] % p, sv[HALF + j] % p, 1] for j in range(SLOTS - HALF)]

# DP over signs
dp = [{0, 1}]
parent = []
for j in range(len(target)):
    newdp = set()
    par = {}
    for sj in (0, 1):
        Dj = pts[j] if sj == 0 else neg(pts[j])
        for sj1 in (0, 1):
            Dj1 = pts[j + 1] if sj1 == 0 else neg(pts[j + 1])
            s = add(Dj, Dj1, p)
            if s is not None and s[0] == target[j]:
                newdp.add(sj1)
                par.setdefault(sj1, []).append(sj)
    dp.append(newdp)
    parent.append(par)
    print('j=%d 可达 %s' % (j, sorted(newdp)))
