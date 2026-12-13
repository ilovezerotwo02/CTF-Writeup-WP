"""用反解出的 20 个 16 位采样（c7 逆）拼出候选 16 字节启动态，喂 mix12 检验 V 方程。

思路：width=128 位 = 16 字节 = 8 个 16 位字，与 trace 里 20 条观测的采样同源。
把所有连续 16 字节窗口（LE/BE/按观测顺序/按 round 顺序）都当 x1 试一遍。
"""
import itertools
import os
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c7 import c7
import mix12 as MX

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
    obs = [struct.unpack_from('<IIIHH', tr, ooff + 16 * i) for i in range(nobs)]
    return obs


_INV = {}


def inv1(rnd, cap):
    key = (rnd, cap)
    if key not in _INV:
        _INV[key] = [b for b in range(0x10000) if c7(rnd, b) == cap]
    return _INV[key]


def trial(x4, se, expect_end=271):
    v, pos, tot = MX.vs(list(x4), se)
    if len(v) != 6:
        return None
    if any((not isinstance(t, int)) or not (6 <= t <= 0x1000) for t in v):
        return None
    if pos != tot:
        return None
    return v


def main():
    es = entries()
    for ei, (cap, hint, tr, se) in enumerate(es):
        obs = trace_tables(tr)
        samples_round = [inv1(o[0], o[3])[0] for o in sorted(obs, key=lambda o: o[0])]
        samples_file = [inv1(o[0], o[3])[0] for o in obs]
        print('=== entry%d' % ei)
        for tag, arr in (('round', samples_round), ('file', samples_file)):
            raw_le = b''.join(struct.pack('<H', s) for s in arr)
            raw_be = b''.join(struct.pack('>H', s) for s in arr)
            for buf, bn in ((raw_le, 'le'), (raw_be, 'be')):
                for off in range(0, len(buf) - 15):
                    chunk = buf[off:off + 16]
                    x = list(struct.unpack('<4I', chunk))
                    v = trial(x, se)
                    if v:
                        print('  HIT %s/%s off=%d x=%s V=%s' % (tag, bn, off, ['%08x' % t for t in x], v))
                print('  %s/%s windows done' % (tag, bn))
        print('  hint=%s cap=%s' % (hint.hex(), cap.hex()))


if __name__ == '__main__':
    main()
