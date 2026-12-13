"""验证假设：OBS 是按 round 顺序喂给 0x93 的链，初态 = snapshot_hint（16B = 4 u32）。"""
import os
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c7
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
    ncal, nobs, fit, width = struct.unpack_from('<IIII', tr, 8)
    coff, ooff = struct.unpack_from('<II', tr, 24)
    cals = [struct.unpack_from('<IHHIHH', tr, coff + 16 * i) for i in range(ncal)]
    obs = [struct.unpack_from('<IIIHH', tr, ooff + 16 * i) for i in range(nobs)]
    return cals, obs


def to_state(b16):
    return list(struct.unpack('<4I', b16))


def chain(obs, st0, port_of=lambda p: p, order='round'):
    if order == 'round':
        seq = sorted(obs, key=lambda o: o[0])
    elif order == 'round_desc':
        seq = sorted(obs, key=lambda o: -o[0])
    else:
        seq = list(obs)
    st = list(st0)
    got = []
    for (rnd, stim, port, cap, wid) in seq:
        out, st = samp93(port, stim, st)
        got.append((rnd, out, cap))
    return got


def main():
    es = entries()
    for ei, (cap, hint, tr, se) in enumerate(es):
        cals, obs = trace_tables(tr)
        cands = {
            'hint': hint,
            'hint_le_rev': hint[::-1],
            'trace_nonce[:16]': tr[32:48],
            'trace_nonce[16:32]': tr[48:64],
            'zero': bytes(16),
            'cap16': cap,
        }
        for cn, c in cands.items():
            for order in ('round', 'file', 'round_desc'):
                got = chain(obs, to_state(c), order=order)
                hit = sum(1 for (r, o, w) in got if o == w)
                if hit:
                    print('entry%d %s order=%s hit=%d/20' % (ei, cn, order, hit))
        # 基线：全零状态
        print('entry%d done' % ei)


if __name__ == '__main__':
    main()
