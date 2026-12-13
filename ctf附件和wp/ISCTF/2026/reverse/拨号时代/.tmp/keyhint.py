"""用 snapshot_hint 等 16 字节候选当 0xb4 的启动态 x1，看能否过 w18<6 校验。"""
import itertools
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cal93
import runb4

ENTRIES = []


def load():
    import cal93 as C
    data = open(C.SD, 'rb').read()
    n = struct.unpack_from('<I', data, 8)[0]
    p = 12
    out = []
    for i in range(n):
        cap = data[p:p + 16]
        hint = data[p + 16:p + 32]
        tl, sl = struct.unpack_from('<II', data, p + 32)
        p += 40
        tr = data[p:p + tl]
        p += tl
        se = data[p:p + sl]
        p += sl
        out.append((cap, hint, tr, se))
    return out


def try_key(key16, se, label):
    endoff = struct.unpack_from('<I', se, 96)[0]
    sess = se[:endoff]
    try:
        w0, out, _, _ = runb4.run_b4(key16, sess, maxsteps=3_000_000)
    except Exception as e:
        return ('EXC %s' % type(e).__name__, None)
    return (w0, out.hex())


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ents = load()
    print('entries:', len(ents))
    for i, (cap, hint, tr, se) in enumerate(ents):
        print('  e%d cap=%s hint=%s' % (i, cap.hex(), hint.hex()))

    cands = []
    for i, (cap, hint, tr, se) in enumerate(ents):
        cands.append(('e%d.hint' % i, hint))
        cands.append(('e%d.hint_rev' % i, hint[::-1]))
        cands.append(('e%d.cap' % i, cap))
        cands.append(('e%d.trace_nonce0' % i, tr[32:48]))
        cands.append(('e%d.sess_nonce0' % i, se[16:32]))
        cands.append(('e%d.zero' % i, bytes(16)))

    print()
    for i, (cap, hint, tr, se) in enumerate(ents):
        for label, k in cands:
            if not label.startswith('e%d.' % i) and 'zero' not in label:
                continue
            w0, out = try_key(k, se, label)
            mark = ' <<<' if out and w0 != 0xE404 and w0 != 0xE403 and w0 != 0xE405 else ''
            print('  e%d key=%-18s %s -> w0=%s out=%s%s'
                  % (i, label, k.hex(), hex(w0) if isinstance(w0, int) else w0,
                     out[:64] if out else '-', mark))
