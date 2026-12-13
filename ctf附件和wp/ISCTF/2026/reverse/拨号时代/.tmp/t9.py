import struct

M32 = 0xffffffff


def rev16(w):
    return ((w & 0xff) << 8) | ((w >> 8) & 0xff)


def enc(a, b):
    """reimplementation of firmware op 0xc7: f(a=[x2], b=[x2+4]) -> 16-bit value"""
    a &= M32
    b &= M32
    q = (a * 0x24924925) >> 32
    q = q + ((a - q) >> 1)
    q = q >> 2
    q = (q - ((q << 3) & M32)) & M32
    base = (a + q) & M32
    A = (b * 0x9e37 + a * 0x6d2b + 0x1f3d) & M32
    lo = A & 0xffff
    sh1 = (base + 1) & 31
    sh2 = (base ^ 0xf) & 31
    v = ((A << sh1) & 0xfffe) | (lo >> sh2)
    v ^= 0xa73d
    if a & 1:
        v = rev16(v)
    return v & 0xffff


sd = open('apk/assets/backup_session.bin', 'rb').read()
off = 12
tl, sl = struct.unpack('<II', sd[off + 32:off + 40])
off += 40
tr = sd[off:off + tl]
ncal, nobs = struct.unpack('<II', tr[8:16])
caloff, obsoff = struct.unpack('<II', tr[24:32])
cals = [struct.unpack('<IHHIHH', tr[caloff + i * 16:caloff + i * 16 + 16]) for i in range(ncal)]
obs = [struct.unpack('<IIIHH', tr[obsoff + i * 16:obsoff + i * 16 + 16]) for i in range(nobs)]

print('=== calibration check with pure-python enc(round, known_word) ===')
for i, (rnd, kw, res, port, cap, wd) in enumerate(cals):
    v = enc(rnd, kw)
    print('  cal%2d round=%d kw=%#06x port=%#010x cap=%#06x -> %#06x %s'
          % (i, rnd, kw, port, cap, v, 'MATCH' if v == cap else '*** MISS'))

print()
print('=== invert observations: find b with enc(round, b) == captured ===')
for (rnd, stim, port, cap, wd) in obs:
    hits = [b for b in range(0, 0x10000) if enc(rnd, b) == cap]
    print('  round=%2d stim=%08x cap=%#06x -> b candidates %s'
          % (rnd, stim, cap, [hex(h) for h in hits[:6]]))
