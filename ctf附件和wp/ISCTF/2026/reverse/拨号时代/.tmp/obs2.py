"""假设：OBS 的 cap = c7(round, samp93(port, stim, state))，state 就是 16 字节启动 SRAM。

CAL 已证实 cap = c7(round, known)：c7 是采样值的编码器。
若 OBS 也是同一编码器，则 inv_c7(round, cap) 得到的就是 samp93 的真实 16 位输出。
于是问题变成：找一个 4×u32 初态 st0，使 samp93 链的输出序列 == 反解序列。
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


_TAB = {}


def inv_c7(rnd, cap):
    key = (rnd, cap)
    if key not in _TAB:
        _TAB[key] = [b for b in range(0x10000) if c7(rnd, b) == cap]
    return _TAB[key]


def sagawa(st, n=64):
    """简易 xorshift 生成器，用于探索初态空间。"""
    s = st & 0xFFFFFFFF
    out = []
    for _ in range(n):
        s ^= (s << 13) & 0xFFFFFFFF
        s ^= s >> 17
        s ^= (s << 5) & 0xFFFFFFFF
        out.append(s)
    return out


def chain_out(obs_sorted, st0):
    st = list(st0)
    res = []
    for (rnd, stim, port, capv, wid) in obs_sorted:
        out, st = samp93(port, stim, st)
        res.append(out)
    return res


def main():
    es = entries()
    for ei, (cap, hint, tr, se) in enumerate(es):
        cals, obs = trace_tables(tr)
        obs_sorted = sorted(obs, key=lambda o: o[0])
        want = []
        for (rnd, stim, port, capv, wid) in obs_sorted:
            cands = inv_c7(rnd, capv)
            want.append(cands[0] if len(cands) == 1 else None)
        print('=== entry%d  want=%s' % (ei, ['%04x' % w if w is not None else '??' for w in want]))
        # 试各种初态
        cands0 = {
            'zero': [0, 0, 0, 0],
            'hint': list(struct.unpack('<4I', hint)),
            'hint_rev': list(struct.unpack('<4I', hint[::-1])),
            'trace_nonce[:16]': list(struct.unpack('<4I', tr[32:48])),
            'trace_nonce[16:32]': list(struct.unpack('<4I', tr[48:64])),
            'sess_nonce[:16]': list(struct.unpack('<4I', se[16:32])),
            'sess_nonce[16:32]': list(struct.unpack('<4I', se[32:48])),
        }
        for nm, st0 in cands0.items():
            got = chain_out(obs_sorted, st0)
            hit = sum(1 for g, w in zip(got, want) if w is not None and g == w)
            print('  %-20s hit=%2d/20  got=%s' % (nm, hit, ' '.join('%04x' % g for g in got[:8])))


if __name__ == '__main__':
    main()
