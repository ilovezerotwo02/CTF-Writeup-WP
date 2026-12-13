import hashlib
import struct
import sys
import time

import arm64

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())
m = arm64.Mem()
m.add(0x1000000, 0x20000)
m.wr(0x1000000, 0x484, fw[0:0x484])
m.wr(0x1010484, 0x1588, fw[0x484:0x484 + 0x1588])
cpu = arm64.CPU(m, prog, 0x1010484)
cpu.ret_sentinel = 0xdead0000
STK = 0x2000000
m.add(STK, 0x80000)
m.add(0x20004000, 0x1000)
STATE = 0x3000000
m.add(STATE, 0x1000)
BUF = 0x3010000
m.add(BUF, 0x4000)
OUT = 0x3030000
m.add(OUT, 0x1000)
orig = cpu.exec_one


class Stop(Exception):
    pass


def run(se, pe, x1):
    m.wr(STATE, 16, x1)
    m.wr(BUF, 0x4000, b'\0' * 0x4000)
    m.wr(BUF, len(se), se)
    cpu.SP = STK + 0x70000
    cpu.X = [0] * 32
    cpu.X[0] = 0xb4
    cpu.X[1] = STATE
    cpu.X[2] = BUF
    cpu.X[3] = pe
    cpu.X[4] = OUT
    cpu.X[30] = 0xdead0000
    cpu.pc = 0x1010484
    cap = {'w18': None}

    def patched(mn, ops, addr):
        if addr == 0x1010ac0:
            cap['w18'] = cpu.get('w18')
            raise Stop
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=200000000)
    except Stop:
        pass
    except Exception as e:
        cpu.exec_one = orig
        return None, 'EXC %r' % e
    cpu.exec_one = orig
    w = cap['w18']
    if w is None:
        return None, 'finished ret=%#x' % cpu.X[0]
    ok = 6 <= w <= 0x1000
    return (w, ok), ('PASS' if ok else 'fail')


def parse(path):
    sd = open(path, 'rb').read()
    n, = struct.unpack('<I', sd[8:12])
    off = 12
    recs = []
    for _ in range(n):
        cid = sd[off:off + 16]
        hint = sd[off + 16:off + 32]
        tl, sl = struct.unpack('<II', sd[off + 32:off + 40])
        off += 40
        tr = sd[off:off + tl]
        off += tl
        se = sd[off:off + sl]
        off += sl
        recs.append([cid, hint, tr, se])
    return recs


recs = parse('apk/assets/backup_session.bin')
only = int(sys.argv[1]) if len(sys.argv) > 1 else None

for si, (cid, hint, tr, se) in enumerate(recs):
    if only is not None and si != only:
        continue
    pe, = struct.unpack('<I', se[96:100])
    cands = []
    for hi, (c2, h2, t2, s2) in enumerate(recs):
        cands.append(('hint%d' % hi, h2))
    cands += [('cid%d' % si, cid), ('sha%d' % si, se[48:64]),
              ('nonce%d' % si, se[16:32]), ('zero', b'\0' * 16),
              ('fwsha', hashlib.sha256(fw).digest()[:16])]
    for name, x1 in cands:
        t0 = time.time()
        res, msg = run(se, pe, x1)
        print('sess%d %-8s %-34s w18=%s  (%.1fs)' %
              (si, name, x1.hex(), msg, time.time() - t0))
        sys.stdout.flush()
