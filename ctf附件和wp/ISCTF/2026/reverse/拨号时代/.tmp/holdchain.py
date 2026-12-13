"""验证跨会话状态链：rec0 的 20 轮 OBS 后，再喂 D5HOLD 的 4 条观测，
看是否能让 rec1/rec2 的 OBS 命中（即 hold 观测是桥接两个会话的续采片段）。"""
import struct
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import model93
from chain_all import parse_trace

A = r'.tmp\apk'
d = open(A + r'\assets\backup_session.bin', 'rb').read()
n = struct.unpack_from('<I', d, 8)[0]
es, off = [], 12
for _ in range(n):
    tl, sl = struct.unpack_from('<2I', d, off + 32)
    es.append(dict(cap=d[off:off + 16], hint=d[off + 16:off + 32],
                   trace=d[off + 40:off + 40 + tl],
                   sess=d[off + 40 + tl:off + 40 + tl + sl]))
    off += 40 + tl + sl


def st_of(b):
    return list(struct.unpack('<4I', b))


def run(seed, obs, tag=''):
    st = list(seed)
    hit, outs = 0, []
    for o in sorted(obs, key=lambda x: x['rnd']):
        v, st = model93.samp93(o['rnd'], o['stim'], st)
        outs.append((o['rnd'], o['cap'], v))
        hit += (o['cap'] == v)
    print('%s hit %d/%d end=%s' % (tag, hit, len(obs), [hex(x) for x in st]))
    return st, outs


def main():
    ends = {}
    for ri, e in enumerate(es):
        t = parse_trace(e['trace'])
        ends[ri], _ = run(st_of(e['hint']), t['obs'], 'rec%d seed=hint   ' % ri)

    hold = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
    cnt = struct.unpack_from('<I', hold, 8)[0]
    start = struct.unpack_from('<I', hold, 12)[0]
    hob = []
    for i in range(cnt):
        rnd, stim, port, cap, w = struct.unpack_from('<IIIHH', hold, 16 + i * 16)
        hob.append(dict(rnd=rnd, stim=stim, cap=cap))
    print('hold cnt=%d start=%d' % (cnt, start),
          [(h['rnd'], hex(h['stim']), hex(h['cap'])) for h in hob])

    # 从 rec0 的链末继续走 4 条 hold 观测
    st = list(ends[0])
    for h in hob:
        v, st = model93.samp93(h['rnd'], h['stim'], st)
        print('  hold rnd=%d -> %#06x  (cap=%#06x) st=%s' %
              (h['rnd'], v, h['cap'], [hex(x) for x in st]))
    print('after4 =', [hex(x) for x in st])

    for target in (1, 2):
        tt = parse_trace(es[target]['trace'])
        run(st, tt['obs'], '  rec%d OBS from hold-state' % target)


if __name__ == '__main__':
    main()
