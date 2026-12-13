import struct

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
        off0 = off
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


recs = parse('apk/assets/backup_session.bin')
for si, (cid, hint, tr, se) in enumerate(recs):
    obsoff, = struct.unpack('<I', tr[28:32])
    nobs, = struct.unpack('<I', tr[12:16])
    print('=== rec%d' % si)
    for i in range(nobs):
        o = obsoff + i * 16
        rnd, stim, port, cap, wd = struct.unpack('<IIIHH', tr[o:o + 16])
        lo, hi = stim & 0xffff, stim >> 16
        inv = None
        for b in range(0x10000):
            if enc(rnd, b) == cap:
                inv = b
                break
        m_lo = 'LO' if enc(rnd, lo) == cap else '  '
        m_hi = 'HI' if enc(rnd, hi) == cap else '  '
        print('r%02d port=%x stim=%08x lo=%04x hi=%04x cap=%04x inv=%04x %s%s' %
              (rnd, port, stim, lo, hi, cap, inv, m_lo, m_hi))
