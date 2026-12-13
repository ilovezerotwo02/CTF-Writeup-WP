"""曲线簿: 完整求解
1) 链式约束定 D_0..D_39 (curve11 已得到每槽 2 候选, 结构上是全局取负)
2) Pohlig-Hellman 求 y_i = log_G D_i  (N 光滑, 最大素因子 97)
3) 解 M x = y (mod N) 得 40 个刻度 x_i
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
G = reduce_pair([int(x) for x in d['G'][0]], [int(x) for x in d['G'][1]], p)

cands = []
for i in range(40):
    u = [tv[i] % p, sv[i] % p, 1]
    cands.append([(u, list(v)) for v in v_from_u(u, p)])
target = [[tv[40 + j] % p, sv[40 + j] % p, 1] for j in range(39)]

# ---- 链式搜索所有可行完整链 ----
chains = []


def dfs(i, acc):
    if i == 39:
        chains.append(acc[:])
        return
    cur = acc[-1]
    for y in cands[i + 1]:
        r = add(cur, y, p)
        if r is not None and r[0] == target[i]:
            acc.append(y)
            dfs(i + 1, acc)
            acc.pop()


for x0 in cands[0]:
    dfs(0, [x0])
print('完整可行链数', len(chains))

# ---- Pohlig-Hellman ----
FAC = {2: 3, 5: 1, 7: 1, 19: 1, 41: 1, 43: 1, 59: 1, 73: 1, 79: 1, 83: 1, 89: 1, 97: 1}
primes = sorted(FAC)


def key(pt):
    if pt is None:
        return None
    u, v = pt
    return (tuple(u), tuple(v))


def bsgs(base, tgt, order, p):
    import math
    m = int(math.isqrt(order - 1)) + 1
    tbl = {}
    cur = None
    for j in range(m):
        tbl[key(cur)] = j
        cur = add(cur, base, p)
    # cur = m*base
    factor = cur
    negative = neg(factor)
    y = tgt
    for i in range(m + 1):
        kk = key(y)
        if kk in tbl:
            return (i * m + tbl[kk]) % order
        y = add(y, negative, p)
    return None


def ph(G, H, N, FAC, p):
    # 求 log_G H
    residues, mods = [], []
    for q, e in FAC.items():
        qe = q ** e
        Ne = N // qe
        Gi = mul(Ne, G, p)
        Hi = mul(Ne, H, p)
        # 在阶 q^e 子群中求 x mod q^e, 逐位
        x = 0
        gamma = Gi
        for k in range(e):
            qk = q ** k
            # 目标: ((H - x G) * (N/q^(k+1))) 与 gamma 的 BSGS
            tgt = mul(Ne // (q ** (k + 1)) if Ne % (q ** (k + 1)) == 0 else N // (q ** (k + 1)), H, p)
            base = mul(N // q, G, p)
            # 更标准: 用 (H - xG) 的 q^(k+1) 分量
            hx = add(H, neg(mul(x, G, p)), p)
            base = mul(N // q, G, p)
            tgt = mul(N // (q ** (k + 1)), hx, p)
            d = bsgs(base, tgt, q, p)
            if d is None:
                return None
            x += d * qk
        residues.append(x % qe)
        mods.append(qe)
    # CRT
    from functools import reduce as freduce
    M = 1
    for m in mods:
        M *= m
    r = 0
    for a, m in zip(residues, mods):
        Mi = M // m
        r = (r + a * Mi * pow(Mi, -1, m)) % M
    return r % M


chain = chains[0]
ys = []
for i, Di in enumerate(chain):
    y = ph(G, Di, N, FAC, p)
    ok = (y is not None and mul(y, G, p) == Di)
    ys.append(y)
    print('y_%2d = %s  verify=%s' % (i, y, ok))
    if y is None or not ok:
        raise SystemExit('dlog 失败 %d' % i)
json.dump({'y': [str(x) for x in ys]}, open('curve_y.json', 'w'))
