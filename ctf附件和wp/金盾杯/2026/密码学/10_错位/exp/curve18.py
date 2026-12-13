"""Hensel 逐位求解 M x = y (mod 8): 从 mod 2 起, 每级把未知数模 2^t 提升"""
import itertools
import json

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]
ys = [int(x) for x in json.load(open('curve_y.json'))['y']]
n = 40


def solve_level(M, b, t, n):
    """返回全部 x mod 2^t (可能多个)"""
    mod = 1 << t
    # 枚举 mod 2^t 的所有解: 自由维 = n - rank, 这里 rank=38 -> 4 解
    # 用 GF(2) 求特解 + 核, 再验证
    A = [[M[i][j] % 2 for j in range(n)] + [b[i] % 2] for i in range(n)]
    piv = {}
    r = 0
    for c in range(n):
        pr = None
        for i in range(r, n):
            if A[i][c] % 2:
                pr = i
                break
        if pr is None:
            continue
        A[r], A[pr] = A[pr], A[r]
        for i in range(n):
            if i != r and A[i][c] % 2:
                A[i] = [(A[i][k] - A[r][k]) % 2 for k in range(n + 1)]
        piv[c] = r
        r += 1
    free = [c for c in range(n) if c not in piv]
    sols = []
    for vals in itertools.product(range(2), repeat=len(free)):
        x = [0] * n
        for c, v in zip(free, vals):
            x[c] = v
        for c, rw in piv.items():
            x[c] = (A[rw][n] + sum(A[rw][k] * x[k] for k in range(n))) % 2
        sols.append(x)
    # 提升到 mod 2^t
    cur = sols
    for level in range(1, t):
        mod = 1 << (level + 1)
        newcur = []
        for base in cur:
            for delta in itertools.product(range(2), repeat=n):
                x = [(base[k] + (delta[k] << level)) % mod for k in range(n)]
                ok = True
                for i in range(n):
                    s = sum(M[i][j] * x[j] for j in range(n)) % mod
                    if s != b[i] % mod:
                        ok = False
                        break
                if ok:
                    newcur.append(x)
        # 去重
        seen = set()
        cur = []
        for x in newcur:
            k = tuple(x)
            if k not in seen:
                seen.add(k)
                cur.append(x)
        print('level mod %d: %d 解' % (mod, len(cur)))
        if not cur:
            return []
    return cur


sols = solve_level(M, ys, 3, n)
print('mod 8 解数', len(sols))
json.dump({'sols8': [[str(v) for v in s] for s in sols[:8]]}, open('sols8.json', 'w'))
