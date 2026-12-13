"""把 CAL(12)+OBS(20) 合并成一条 0x93 链，按 round 排序推进状态，逐项比对 cap。

规格：采集格式.txt
  - 校准项 16B: round u32 | known_word u16 | reserved u16 | port u32 | captured u16 | width u16
  - 观测项 16B: round u32 | stimulus u32 | port u32 | captured u16 | width u16
  - 各表的物理排列为采集批次顺序；round 标识逻辑顺序。
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from model93 import samp93
import cal93

M = 0xFFFFFFFF


def parse_trace(tr):
    ncal, nobs, fit, wbits, coff, ooff = struct.unpack_from('<6I', tr, 8)
    nonce = tr[32:64]
    lost_addr, lost_bytes = struct.unpack_from('<2I', tr, 64)
    cals = []
    for i in range(ncal):
        rnd, known, resv, port, cap, w = struct.unpack_from('<IHHIHH', tr, coff + 16 * i)
        cals.append(dict(rnd=rnd, known=known, port=port, cap=cap, w=w))
    obs = []
    for i in range(nobs):
        rnd, stim, port, cap, w = struct.unpack_from('<IIIHH', tr, ooff + 16 * i)
        obs.append(dict(rnd=rnd, stim=stim, port=port, cap=cap, w=w))
    return dict(ncal=ncal, nobs=nobs, fit=fit, wbits=wbits, nonce=nonce,
                lost_addr=lost_addr, lost_bytes=lost_bytes, cals=cals, obs=obs)


def build_seq(t, mode='round'):
    """返回 [(kind, rnd, word, port, cap)]，按 mode 排序。"""
    items = []
    for i, c in enumerate(t['cals']):
        items.append(('CAL', c['rnd'], c['known'] & 0xFFFF, c['port'], c['cap'], i))
    for i, o in enumerate(t['obs']):
        items.append(('OBS', o['rnd'], o['stim'] & M, o['port'], o['cap'], i))
    if mode == 'round':
        items.sort(key=lambda x: (x[1], 0 if x[0] == 'CAL' else 1, x[5]))
    elif mode == 'round_obs_first':
        items.sort(key=lambda x: (x[1], 0 if x[0] == 'OBS' else 1, x[5]))
    elif mode == 'cal_then_obs':
        items.sort(key=lambda x: (0 if x[0] == 'CAL' else 1, x[1], x[5]))
    elif mode == 'obs_then_cal':
        items.sort(key=lambda x: (0 if x[0] == 'OBS' else 1, x[1], x[5]))
    elif mode == 'file':
        pass
    return items


def run_chain(seq, st0, ab='round_port'):
    """ab: 'round_port' -> a=round, b=word ; 'port_round' -> a=port, b=word"""
    st = list(st0)
    hit = 0
    details = []
    for kind, rnd, word, port, cap, idx in seq:
        if ab == 'round_port':
            a = rnd
        elif ab == 'port_round':
            a = port
        elif ab == 'port_lo':
            a = port & 0xFFFF
        else:
            a = rnd
        out, st = samp93(a, word, st)
        ok = (out == cap)
        if ok:
            hit += 1
        details.append((kind, rnd, word, port, cap, out, ok))
    return hit, details


def seeds(t):
    s = {}
    s['zero'] = [0, 0, 0, 0]
    h = t.get('hint') or b'\0' * 16
    s['hint'] = list(struct.unpack('<4I', h[:16]))
    s['hint_rev'] = list(struct.unpack('<4I', h[::-1][:16]))
    s['trnonce_lo'] = list(struct.unpack('<4I', t['nonce'][:16]))
    s['trnonce_hi'] = list(struct.unpack('<4I', t['nonce'][16:32]))
    return s


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    for rec in range(3):
        tr, se = cal93.load_rec(rec)
        t = parse_trace(tr)
        cap, hint = struct.unpack_from('<16s16s', se_get_hint(rec))
        t['hint'] = hint
        print('=== rec%d  hint=%s  lost=%#x/%d  nonce=%s' %
              (rec, hint.hex(), t['lost_addr'], t['lost_bytes'], t['nonce'][:8].hex()))
        for mode in ('round', 'round_obs_first', 'cal_then_obs', 'obs_then_cal', 'file'):
            seq = build_seq(t, mode)
            for ab in ('round_port', 'port_round', 'port_lo'):
                for name, st0 in seeds(t).items():
                    hit, det = run_chain(seq, st0, ab)
                    if hit:
                        print('  mode=%-16s ab=%-11s seed=%-11s hit=%d/%d' %
                              (mode, ab, name, hit, len(seq)))
                        for d in det:
                            if d[6]:
                                print('     ', d[0], 'rnd=%d word=%#x port=%#x want=%#x got=%#x' % d[1:6])


def se_get_hint(rec):
    """从 backup_session.bin 取该 entry 的 (cap, hint)。"""
    data = open(cal93.SD, 'rb').read()
    n = struct.unpack_from('<I', data, 8)[0]
    off = 12
    for i in range(n):
        cap = data[off:off + 16]
        hint = data[off + 16:off + 32]
        tl, sl = struct.unpack_from('<2I', data, off + 32)
        if i == rec:
            return cap + hint
        off += 40 + tl + sl
    raise IndexError(rec)


if __name__ == '__main__':
    main()
