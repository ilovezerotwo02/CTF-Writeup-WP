"""OBS 里 c7 的 a/b 到底取什么：暴力 a，b 取 stim 的各种拆法。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cal93
from c7 import c7, parse_trace


def probe():
    tr, se = cal93.load_rec(0)
    cals, obs = parse_trace(tr)
    rnd, stim, port, cap, w = obs[0]
    print('target: rnd=%d stim=%#010x port=%#010x cap=%#06x' % (rnd, stim, port, cap))

    bs = {
        'stim_lo': stim & 0xFFFF,
        'stim_hi': (stim >> 16) & 0xFFFF,
        'port_lo': port & 0xFFFF,
        'port_hi': (port >> 16) & 0xFFFF,
        'round': rnd,
        'zero': 0,
    }
    for name, b in bs.items():
        found = []
        for a in range(0x10000):
            if c7(a, b) == cap:
                found.append(a)
                if len(found) > 6:
                    break
        print('  b=%-8s(%#06x) -> a candidates %s' % (name, b, [hex(x) for x in found[:7]]))

    # 反过来：a=round 固定，暴力 b 全 16 位（已做过），检查 b 与 stim 的关系
    print()
    print('--- b 与 stim 的关系（a=round） ---')
    for (r, s, p, c, wd) in obs[:6]:
        cand = [b for b in range(0x10000) if c7(r, b) == c]
        b = cand[0]
        print('  rnd=%-2d stim_lo=%#06x b=%#06x  b^stimlo=%#06x  b-stimlo=%#06x  b+stimlo=%#06x'
              % (r, s & 0xFFFF, b, b ^ (s & 0xFFFF), (b - (s & 0xFFFF)) & 0xFFFF,
                 (b + (s & 0xFFFF)) & 0xFFFF))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    probe()
