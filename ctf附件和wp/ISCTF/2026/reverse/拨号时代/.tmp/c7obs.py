"""用已破解的 c7(round, word) 验证 OBS 项：cap 应等于 c7(round, stimulus)。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cal93
from c7 import c7, parse_trace


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for n in range(3):
        tr, se = cal93.load_rec(n)
        cals, obs = parse_trace(tr)
        hit = 0
        print('=== entry %d : obs test ===' % n)
        for (r, stim, port, cap, w) in obs:
            got = c7(r, stim)
            ok = got == cap
            hit += ok
            print('  rnd=%-2d stim=%#010x port=%#010x want=%#06x got=%#06x %s'
                  % (r, stim, port, cap, got, 'OK' if ok else '--'))
        print('  OBS hit = %d/%d' % (hit, len(obs)))
        # 顺带核 cal
        ch = sum(1 for (r, k, p, c, w) in cals if c7(r, k) == c)
        print('  CAL hit = %d/%d' % (ch, len(cals)))
        print()
