"""先用 c7 反解出每条 OBS 的真实采样值（16 位），再验证 samp93 链。

CAL 已证实 cap = c7(round, known)，c7 对固定 round 在 16 位上是双射。
故 OBS 的 cap 也应满足 cap = c7(round, sample16)，sample16 是带状态采样器的输出。
"""
import os
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c7 import c7
from model93 import samp93

SD = open(os.path.join(HERE, 'apk', 'assets', 'backup_session.bin'), 'rb').read()


def entries():
    n = struct.unpack_from('<I', SD, 8)[0]
    p, out = 12, []
    for _ in range(n):
        cap = SD[p:p + 16]; hint = SD[p + 16:p + 32]
        tl, sl = struct.unpack_from('<II', SD, p + 32)
        p += 40
        tr = SD[p:p + tl]; p += tl
        se = SD[p:p + sl]; p += sl
        out.append((cap, hint, tr, se))
    return out


def trace_tables(tr):
    ncal, nobs = struct.unpack_from('<II', tr, 8)
    coff, ooff = struct.unpack_from('<II', tr, 24)
    cals = [struct.unpack_from('<IHHIHH', tr, coff + 16 * i) for i in range(ncal)]
    obs = [struct.unpack_from('<IIIHH', tr, ooff + 16 * i) for i in range(nobs)]
    return cals, obs


_INV = {}


def inv_c7(rnd, cap):
    """返回所有满足 c7(rnd, b) == cap 的 16 位 b。"""
    key = (rnd, cap)
    if key in _INV:
        return _INV[key]
    out = [b for b in range(0x10000) if c7(rnd, b) == cap]
    _INV[key] = out
    return out


def main():
    for ei, (cap, hint, tr, se) in enumerate(entries()):
        cals, obs = trace_tables(tr)
        print('=== entry%d  obs=%d cal=%d' % (ei, len(obs), len(cals)))
        rows = []
        for (rnd, stim, port, capv, wid) in sorted(obs, key=lambda o: o[0]):
            cands = inv_c7(rnd, capv)
            rows.append((rnd, stim, port, capv, cands))
            print('  rnd=%2d stim=%08x port=%08x cap=%04x -> %s' %
                  (rnd, stim, port, capv, ' '.join('%04x' % c for c in cands) if len(cands) <= 8 else '(%d cands)' % len(cands)))
        # 用 hint 作初态跑 samp93 链，看输出是否落在候选集里
        for cn, st0 in (('hint', list(struct.unpack('<4I', hint))),
                        ('zero', [0, 0, 0, 0])):
            st = list(st0)
            hit = 0
            detail = []
            for (rnd, stim, port, capv, cands) in rows:
                out, st = samp93(port, stim, st)
                ok = out in cands
                hit += ok
                detail.append(('OK' if ok else 'no') + ':%04x' % out)
            print('  [%s] hit=%d/%d  %s' % (cn, hit, len(rows), ' '.join(detail)))


if __name__ == '__main__':
    main()
