import struct

M32 = 0xffffffff
sd = open('apk/assets/backup_session.bin', 'rb').read()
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
    recs.append((cid, hint, tr, se))


def rol(x, r):
    r &= 31
    return ((x << r) | (x >> (32 - r))) & M32 if r else x


def rot_of(seq):
    hi = ((seq * 0x843) & M32) >> 16
    t = (seq - hi) & M32
    t &= 0xfffe
    w = (hi + (t >> 1)) & M32
    w = (seq + (w >> 4)) & M32
    w = (~w) & M32
    return w & 31


CONST = 0x6d2b79f5
for si, (cid, hint, tr, se) in enumerate(recs):
    pe, = struct.unpack('<I', se[96:100])
    print('### rec%d pe=%d len=%d count=%d' % (si, pe, len(se), struct.unpack('<I', se[8:12])[0]))
    body = se[128:pe]
    for o in range(0, len(body) - 8):
        op = body[o]
        if op > 1:
            continue
        seq = struct.unpack('<H', body[o + 2:o + 4])[0]
        if seq > 7:
            continue
        w4, = struct.unpack('<I', body[o + 4:o + 8])
        rot = rot_of(seq)
        imp = rol((w4 ^ CONST) & M32, rot)
        i = body[o + 2] & 7
        j = (body[o + 2] + 3) & 7
        print('  +%3d op=%d fl=%02x seq=%d w4=%08x rot=%2d i=%d j=%d imp=%08x' %
              (o, op, body[o + 1], seq, w4, rot, i, j, imp))
