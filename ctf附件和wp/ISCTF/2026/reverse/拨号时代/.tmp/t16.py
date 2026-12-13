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


def decode(tr):
    obsoff, = struct.unpack('<I', tr[28:32])
    nobs, = struct.unpack('<I', tr[12:16])
    got = {}
    for i in range(nobs):
        o = obsoff + i * 16
        rnd, stim, port, cap, wd = struct.unpack('<IIIHH', tr[o:o + 16])
        for b in range(0x10000):
            if enc(rnd, b) == cap:
                got[rnd] = b
                break
    return got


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


fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())
m = arm64.Mem()
m.add(0x1000000, 0x20000)
m.wr(0x1000000, 0x484, fw[0:0x484])
m.wr(0x1010484, 0x1588, fw[0x484:0x484 + 0x1588])
cpu = arm64.CPU(m, prog, 0x1010484)
cpu.ret_sentinel = 0xdead0000
m.add(0x2000000, 0x80000)
m.add(0x20004000, 0x1000)
STATE = 0x3000000
m.add(STATE, 0x1000)
BUF = 0x3010000
m.add(BUF, 0x8000)
OUT = 0x3030000
m.add(OUT, 0x1000)
orig = cpu.exec_one


class Stop(Exception):
    pass


def run(se, pe, x1, catch_checksum=False):
    m.wr(STATE, 16, x1)
    m.wr(BUF, 0x8000, b'\0' * 0x8000)
    m.wr(BUF, len(se), se)
    m.wr(OUT, 0x100, b'\0' * 0x100)
    cpu.SP = 0x2070000
    cpu.X = [0] * 32
    cpu.X[0] = 0xb4
    cpu.X[1] = STATE
    cpu.X[2] = BUF
    cpu.X[3] = pe
    cpu.X[4] = OUT
    cpu.X[30] = 0xdead0000
    cpu.pc = 0x1010484
    cap = {'w18': None, 'n': 0}

    def patched(mn, ops, addr):
        if addr == 0x1010ac0 and catch_checksum:
            cap['w18'] = cpu.get('w18')
            cap['n'] += 1
            if cap['n'] > 32:
                raise Stop
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    err = None
    try:
        cpu.run(maxsteps=400000000)
    except Stop:
        pass
    except Exception as e:
        err = repr(e)
    cpu.exec_one = orig
    return cpu.X[0], m.rd(OUT, 40).to_bytes(40, 'little'), cap, err


recs = parse('apk/assets/backup_session.bin')
diagf = open('apk/assets/diagnostic_trace.bin', 'rb').read()
dw = {}
for i in range(4):
    o = 16 + i * 16
    rnd, stim, port, cap2, wd = struct.unpack('<IIIHH', diagf[o:o + 16])
    for b in range(0x10000):
        if enc(rnd, b) == cap2:
            dw[rnd] = b
            break
print('diag words', {k: hex(v) for k, v in dw.items()})

for si, (cid, hint, tr, se) in enumerate(recs):
    pe, = struct.unpack('<I', se[96:100])
    got = decode(tr)
    tail4 = [got[r] for r in (16, 17, 18, 19)]
    variants = {
        'le16_24': b''.join(struct.pack('<H', w) for w in tail4 + [dw[r] for r in (20, 21, 22, 23)]),
        'be16_24': b''.join(struct.pack('>H', w) for w in tail4 + [dw[r] for r in (20, 21, 22, 23)]),
        'le_only16_19': b''.join(struct.pack('<H', w) for w in tail4),
        'le_0_7': b''.join(struct.pack('<H', got[r]) for r in range(8)),
        'le_0_7_rev': b''.join(struct.pack('<H', got[r]) for r in range(7, -1, -1)),
    }
    for name, x1 in variants.items():
        if len(x1) != 16:
            x1 = (x1 + b'\0' * 16)[:16]
        ret, out40, cap, err = run(se, pe, x1, catch_checksum=True)
        print('sess%d %-12s %s -> ret=%#x w18=%s %s out=%s' %
              (si, name, x1.hex(), ret, cap['w18'] and hex(cap['w18']), err or '', out40.hex()[:40]))
        sys.stdout.flush()
