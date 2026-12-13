import struct
import sys

import arm64

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())

M32 = 0xffffffff


def parse_sessions():
    sd = open('apk/assets/backup_session.bin', 'rb').read()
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


def make_cpu():
    m = arm64.Mem()
    m.add(0x1000000, 0x20000)
    m.wr(0x1000000, 0x484, fw[0:0x484])
    m.wr(0x1010484, 0x1588, fw[0x484:0x484 + 0x1588])
    return m


RECS = parse_sessions()
HDRS = [
    (0, 0, 0, 0xaeabcb85), (1, 1, 0, 0x695c867f), (0, 0, 1, 0xef635396),
    (0, 2, 2, 0x22fa8451), (1, 0, 1, 0xec83075e), (0, 0, 3, 0x52eeaad9),
]


def rot_of(seq):
    hi = ((seq * 0x843) & M32) >> 16
    t = (seq - hi) & 0xfffe
    w = (hi + (t >> 1)) & M32
    w = (seq + (w >> 4)) & M32
    return (~w) & 31


def prologue(x1, se):
    m = make_cpu()
    ST = 0x3000000
    BUF = 0x3010000
    m.add(ST, 0x100)
    m.add(BUF, 0x8000)
    m.add(0x2000000, 0x80000)
    m.wr(ST, 16, x1)
    m.wr(BUF, 0x8000, b'\0' * 0x8000)
    m.wr(BUF, len(se), se)
    cpu = arm64.CPU(m, prog, 0x1010484)
    cpu.ret_sentinel = 0xdead0000
    cpu.SP = 0x2070000
    cpu.X = [0] * 32
    cpu.X[0] = 0xb4
    cpu.X[1] = ST
    cpu.X[2] = BUF
    cpu.X[3] = len(se)
    cpu.X[4] = 0x3001000
    cpu.X[30] = 0xdead0000
    cpu.pc = 0x10105dc
    orig = cpu.exec_one
    stop = {'n': 0}

    def patched(mn, ops, addr):
        if addr == 0x10108d0:
            raise StopIteration
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=300000000)
    except StopIteration:
        pass
    except Exception as e:
        return None, repr(e)
    finally:
        cpu.exec_one = orig
    base = cpu.SP + 0x2080
    return m.rd(base, 0x103c * 2).to_bytes(0x103c * 2, 'little'), None


def w18s(blob, hdrs=None):
    res = []
    for (op, fl, seq, w4) in (hdrs or HDRS):
        rot = rot_of(seq)
        i = seq & 7
        j = (seq + 3) & 7
        slot = blob[op * 0x103c:(op + 1) * 0x103c]
        a = struct.unpack('<I', slot[i * 4:i * 4 + 4])[0]
        b = struct.unpack('<I', slot[j * 4:j * 4 + 4])[0]
        v = a ^ b
        r = ((v >> rot) | (v << (32 - rot))) & M32 if rot else v
        res.append(r ^ 0x6d2b79f5)
    return res


if __name__ == '__main__':
    for si in range(3):
        cid, hint, tr, se = RECS[si]
        print('==== rec%d' % si)
        cands = [
            ('zero', b'\0' * 16), ('hint', hint), ('cid', cid),
            ('nonce16', se[16:32]), ('nonce32', se[32:48]),
            ('trnonce_a', tr[32:48]), ('trnonce_b', tr[48:64]),
            ('rec0_128', se[128:144]),
        ]
        for name, x1 in cands:
            blob, err = prologue(x1, se)
            if blob is None:
                print('  %-10s ERR %s' % (name, err))
                continue
            w = w18s(blob)
            ok = all(6 <= v <= 0x1000 for v in w)
            print('  %-10s %s  w18=%s' % (name, 'OK' if ok else '  ', [hex(v) for v in w]))
            sys.stdout.flush()
