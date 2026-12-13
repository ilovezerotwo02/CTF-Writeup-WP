import hashlib
import struct
import sys

import arm64

M32 = 0xffffffff


def rev16(w):
    return ((w & 0xff) << 8) | ((w >> 8) & 0xff)


def enc(a, b):
    q = (a * 0x24924925) >> 32
    q = (q + ((a - q) >> 1)) & M32
    q >>= 2
    base = (a + q - q * 8) & M32
    A = (b * 0x9e37 + a * 0x6d2b + 0x1f3d) & M32
    v = ((A << ((base + 1) & 31)) & 0xfffe) | ((A & 0xffff) >> ((base ^ 0xf) & 31))
    v ^= 0xa73d
    if a & 1:
        v = rev16(v)
    return v & 0xffff


def parse(path):
    sd = open(path, 'rb').read()
    n, = struct.unpack('<I', sd[8:12])
    off = 12
    out = []
    for _ in range(n):
        cid = sd[off:off + 16]
        hint = sd[off + 16:off + 32]
        tl, sl = struct.unpack('<II', sd[off + 32:off + 40])
        off += 40
        tr = sd[off:off + tl]
        off += tl
        se = sd[off:off + sl]
        off += sl
        out.append((cid, hint, tr, se))
    return out


def decode(tr):
    ncal, nobs, fit, bits = struct.unpack('<IIII', tr[8:24])
    obsoff, = struct.unpack('<I', tr[28:32])
    got = {}
    for i in range(nobs):
        o = obsoff + i * 16
        rnd, stim, port, cap, wd = struct.unpack('<IIIHH', tr[o:o + 16])
        for b in range(0x10000):
            if enc(rnd, b) == cap:
                got[rnd] = b
                break
    return b''.join(struct.pack('<H', got[r]) for r in range(nobs))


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
        return ('done', cpu.X[0]), 'COMPLETED ret=%#x' % cpu.X[0]
    return (w,), 'w18=%#-10x %s' % (w, 'PASS' if 6 <= w <= 0x1000 else 'fail')


recs = parse('apk/assets/backup_session.bin')
si = int(sys.argv[1]) if len(sys.argv) > 1 else 0
cid, hint, tr, se = recs[si]
pe, = struct.unpack('<I', se[96:100])
w40 = decode(tr)
print('sess%d decoded40=%s' % (si, w40.hex()))

cands = [
    ('first16', w40[:16]),
    ('last16', w40[16:32]),
    ('tail16', w40[24:40]),
    ('sha', hashlib.sha256(w40).digest()[:16]),
    ('hint', hint),
    ('zero', b'\0' * 16),
]
for name, x1 in cands:
    res, msg = run(se, pe, x1)
    print('sess%d %-8s %-34s %s' % (si, name, x1.hex(), msg))
    sys.stdout.flush()
