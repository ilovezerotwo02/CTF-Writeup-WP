"""精确求全部一次因子: 逐次 CZ 拆分, 强制成功, 用 pdivexact 保证正确"""
import json
import random
import sys

sys.path.insert(0, '.')
from fpoly import (pmul, ptrim, pgcd, pmonic, psub, pdivexact, peval, inv,
                   pmod, ppowmod, pderiv)


def roots_exact(f, p, seed=5):
    f = pmonic([x % p for x in f], p)
    rnd = random.Random(seed)
    out = []
    stack = [f]
    while stack:
        g = stack.pop()
        dg = len(g) - 1
        if dg <= 0:
            continue
        if dg == 1:
            out.append((-g[0]) % p)
            continue
        # 用 Z^((p-1)/2) 的随机平移反复拆
        done = False
        for _ in range(200):
            a = rnd.randrange(1, p)
            h = ppowmod([(-a) % p, 1], (p - 1) // 2, g, p)
            h = psub(h, [1], p)
            if len(h) - 1 == 0:
                continue
            dd = pgcd(g, h, p)
            k = len(dd) - 1
            if 0 < k < dg:
                stack.append(pmonic(dd, p))
                stack.append(pmonic(pdivexact(g, dd, p), p))
                done = True
                break
        if not done:
            raise RuntimeError('split failed deg=%d' % dg)
    return out


if __name__ == '__main__':
    d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
    p = int(d['p'])
    R = pmonic([int(x) % p for x in json.load(open('curve_R2.json'))['R']], p)
    rs = roots_exact(R, p)
    print('根数', len(rs), '互异', len(set(rs)))
    assert len(rs) == len(R) - 1 == 79 and len(set(rs)) == 79
    assert all(peval(R, r, p) == 0 for r in rs)
    prod = [1]
    for r in rs:
        prod = pmul(prod, [(-r) % p, 1], p)
    print('prod(Z-r) == R :', pmonic(prod, p) == R)
    byi = {}
    for r in rs:
        byi.setdefault(r % 79, []).append(r)
    print('缺槽位', [i for i in range(79) if i not in byi])
    print('多候选', {k: len(v) for k, v in sorted(byi.items()) if len(v) > 1})
    json.dump({'roots': [str(r) for r in rs]}, open('curve_roots.json', 'w'))
