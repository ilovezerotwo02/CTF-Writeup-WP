"""测试 session 之间的状态连续性：rec0 末尾状态 -> rec1 初态等。

另验证 diagnostic_trace.bin 的 4 条观测是否接在某条 session 之后（无复位的继续采集）。
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from model93 import samp93
import cal93
from chain_all import parse_trace
from seedcross import entries

M = 0xFFFFFFFF


def run_obs(t, st0, order='round'):
    st = list(st0)
    hit = 0
    rows = []
    obs = t['obs']
    if order == 'round':
        obs = sorted(obs, key=lambda x: x['rnd'])
    elif order == 'file':
        obs = list(obs)
    for o in obs:
        out, st = samp93(o['rnd'], o['stim'] & M, st)
        ok = out == o['cap']
        hit += ok
        rows.append((o['rnd'], o['stim'], o['cap'], out, ok))
    return hit, st, rows


def parse_hold(path):
    d = open(path, 'rb').read()
    magic = d[:8]
    cnt, start = struct.unpack_from('<2I', d, 8)
    obs = []
    off = 16
    for i in range(cnt):
        rnd, stim, port, cap, w = struct.unpack_from('<IIIHH', d, off + 16 * i)
        obs.append(dict(rnd=rnd, stim=stim, port=port, cap=cap, w=w))
    return magic, cnt, start, obs


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    es = entries()
    states = {}
    for i, (cap, hint, tr, se) in enumerate(es):
        t = parse_trace(tr)
        hit, stf, _ = run_obs(t, list(struct.unpack('<4I', hint)))
        print('rec%d own hint -> %d/20 final=%s' % (i, hit, [hex(x) for x in stf]))
        states[i] = (stf, hit)

    print()
    # 跨 rec 传状态
    for i in range(3):
        stf, _ = states[i]
        for j in range(3):
            if i == j:
                continue
            t = parse_trace(es[j][2])
            hit, stf2, _ = run_obs(t, stf)
            if hit:
                print('rec%d final -> rec%d : %d/20  final=%s' % (i, j, hit, [hex(x) for x in stf2]))

    print()
    hold = os.path.join(os.path.dirname(cal93.SD), 'diagnostic_trace.bin')
    magic, cnt, start, obs = parse_hold(hold)
    print('diagnostic_trace', magic, 'cnt', cnt, 'start', start)
    for o in obs:
        print('  rnd=%d stim=%#x port=%#x cap=%#x w=%d' % (o['rnd'], o['stim'], o['port'], o['cap'], o['w']))
    for i in range(3):
        stf, _ = states[i]
        st = list(stf)
        hit = 0
        rows = []
        for o in obs:
            out, st = samp93(o['rnd'], o['stim'] & M, st)
            ok = out == o['cap']
            hit += ok
            rows.append((o['rnd'], o['cap'], out, ok))
        print('rec%d final -> diagnostic_trace: %d/%d' % (i, hit, len(obs)))
        for r in rows:
            print('    rnd=%d want=%#x got=%#x %s' % (r[0], r[1], r[2], 'OK' if r[3] else ''))


if __name__ == '__main__':
    main()
