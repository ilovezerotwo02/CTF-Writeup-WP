"""沿 0x93 链反向推 hint，得到「更早的启动态」，逐个喂 0xb4 找能解出 CHT5 的那个。"""
import os
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93
from chain_all import parse_trace, build_seq
from model93 import samp93
from chaininv import unstep

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
_PROG = None
M = 0xFFFFFFFF


def prog():
    global _PROG
    if _PROG is None:
        p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                            '--start-address=0x1010484', '--stop-address=0x1011a0c',
                            cal93.FW], capture_output=True, text=True, errors='replace')
        _PROG = arm64.parse(p.stdout, 0x1010484, 0x1011a0c)
    return _PROG


def run_b4(key16, sess, maxsteps=20_000_000):
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)
    mem.add(0x30000000, 0x100)[0:16] = key16
    mem.add(0x30100000, 0x2000)[0:len(sess)] = sess
    mem.add(0x30200000, 0x400)
    cpu = arm64.CPU(mem, prog(), 0x1010484)
    cpu.SP = 0x70070000
    cpu.set('x0', 0xB4)
    cpu.set('x1', 0x30000000)
    cpu.set('x2', 0x30100000)
    cpu.set('x3', len(sess))
    cpu.set('x4', 0x30200000)
    cpu.ret_sentinel = 0xDEAD0000
    try:
        cpu.run(maxsteps=maxsteps)
    except Exception as e:
        return None, None, str(e)[:30]
    sp = 0x70070000 - 0x40f0
    base, buf = mem._find(sp)
    o = sp - base
    return cpu.get('w0'), bytes(buf[o + 0x40:o + 0x90]), None


def entries_raw():
    d = open(cal93.SD, 'rb').read()
    n = struct.unpack_from('<I', d, 8)[0]
    out = []
    off = 12
    for i in range(n):
        cap = d[off:off + 16]
        hint = d[off + 16:off + 32]
        tl, sl = struct.unpack_from('<2I', d, off + 32)
        tr = d[off + 40:off + 40 + tl]
        se = d[off + 40 + tl:off + 40 + tl + sl]
        out.append(dict(cap=cap, hint=hint, trace=tr, sess=se))
        off += 40 + tl + sl
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    es = entries_raw()
    for ri, ent in enumerate(es):
        t = parse_trace(ent['trace'])
        seq = build_seq(t, 'round')
        # 沿链正向推进记录每步的 (b, st) 便于逆推
        st = list(struct.unpack('<4I', ent['hint']))
        hist = [(None, list(st))]
        for kind, rnd, word, port, cap, idx in seq:
            _, st = samp93(rnd, word, st)
            hist.append((word, list(st)))

        # 从链末开始逐轮 unstep
        cursors = []
        cur = list(st)
        cursors.append(('end', list(cur)))
        for k in range(len(hist) - 1, 0, -1):
            b = hist[k][0]
            cur = unstep(cur, b)
            cursors.append(('back%d' % (len(hist) - k), list(cur)))

        endoff = struct.unpack_from('<I', ent['sess'], 96)[0]
        sess = ent['sess'][:endoff]
        found = 0
        for name, w4 in cursors:
            kb = struct.pack('<4I', *[x & M for x in w4])
            variants = {
                'le': kb,
                'be': struct.pack('>4I', *[x & M for x in w4]),
                'le_wordrev': struct.pack('<4I', *[x & M for x in reversed(w4)]),
            }
            for vn, k in variants.items():
                w0, out, err = run_b4(k, sess)
                if out is not None and out[:4] == b'CHT5':
                    print('*** HIT rec%d %s/%s %s w0=%s' % (ri, name, vn, k.hex(), hex(w0)))
                    print('    out=%r' % out[:60])
                    found += 1
        print('rec%d: cursors=%d found=%d' % (ri, len(cursors), found))


if __name__ == '__main__':
    main()
