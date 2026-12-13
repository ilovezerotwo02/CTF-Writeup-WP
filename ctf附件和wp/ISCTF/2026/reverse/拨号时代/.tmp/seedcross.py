"""对三条 record 交叉测试三个 snapshot_hint 作为 0x93 链初态。"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from model93 import samp93
import cal93
from chain_all import parse_trace

M = 0xFFFFFFFF


def entries():
    data = open(cal93.SD, 'rb').read()
    n = struct.unpack_from('<I', data, 8)[0]
    off = 12
    out = []
    for i in range(n):
        cap = data[off:off + 16]
        hint = data[off + 16:off + 32]
        tl, sl = struct.unpack_from('<2I', data, off + 32)
        out.append((cap, hint, data[off + 40:off + 40 + tl], data[off + 40 + tl:off + 40 + tl + sl]))
        off += 40 + tl + sl
    return out


def chain_obs(t, st0):
    st = list(st0)
    hit = 0
    for o in sorted(t['obs'], key=lambda x: x['rnd']):
        out, st = samp93(o['rnd'], o['stim'] & M, st)
        if out == o['cap']:
            hit += 1
    return hit, st


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    es = entries()
    for i, (cap, hint, tr, se) in enumerate(es):
        t = parse_trace(tr)
        print('rec%d own_hint=%s' % (i, hint.hex()))
        for j, (_, h2, _, _) in enumerate(es):
            st0 = list(struct.unpack('<4I', h2))
            hit, stf = chain_obs(t, st0)
            if hit:
                print('   seed=hint%d %s -> OBS hit=%d/20  final=%s' % (j, h2.hex(), hit, stf))
        # 也试 zero
        hit, stf = chain_obs(t, [0, 0, 0, 0])
        if hit:
            print('   seed=zero -> hit=%d/20 final=%s' % (hit, stf))


if __name__ == '__main__':
    main()
