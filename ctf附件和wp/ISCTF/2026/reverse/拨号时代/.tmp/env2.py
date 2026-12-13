import hashlib
import struct
import itertools

import aesgcm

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
    return got, nobs


recs = parse('apk/assets/backup_session.bin')
fw = open('apk/assets/dsp_handler.bin', 'rb').read()
so = open('apk/lib/arm64-v8a/libdial.so', 'rb').read()
fwshas = {'dsp': hashlib.sha256(fw).digest(), 'so': hashlib.sha256(so).digest()}
diag = open('apk/assets/diagnostic_trace.bin', 'rb').read()

# also decode the standalone diagnostic trace rounds 20..23
diagwords = {}
for i in range(4):
    o = 16 + i * 16
    rnd, stim, port, cap, wd = struct.unpack('<IIIHH', diag[o:o + 16])
    for b in range(0x10000):
        if enc(rnd, b) == cap:
            diagwords[rnd] = b
            break
print('diag rounds 20-23 words:', {k: hex(v) for k, v in diagwords.items()})

hits = 0
for si, (cid, hint, tr, se) in enumerate(recs):
    pe, = struct.unpack('<I', se[96:100])
    trsha = hashlib.sha256(tr).digest()
    nonce = tr[32:64]
    body = se[pe:]
    enonce = body[4:16]
    elen, = struct.unpack('<H', body[16:18])
    tag = body[18:34]
    ct = body[34:34 + elen]
    aad = hashlib.sha256(se[:pe]).digest() + trsha + body[:18]
    got, nobs = decode(tr)
    ord40 = b''.join(struct.pack('<H', got[r]) for r in range(nobs))
    be40 = b''.join(struct.pack('>H', got[r]) for r in range(nobs))
    # candidate M values
    cands = {}
    cands['le_all_first32'] = ord40[:32]
    cands['le_all_last32'] = ord40[-32:]
    cands['be_all_first32'] = be40[:32]
    cands['be_all_last32'] = be40[-32:]
    cands['le_first16'] = ord40[:32]
    cands['le_skip4'] = ord40[8:40]
    cands['sha_le40'] = hashlib.sha256(ord40).digest()
    cands['xor2'] = bytes(a ^ b for a, b in zip(ord40[:32], ord40[8:40]))
    for k in ('dsp', 'so'):
        cands['sha40_' + k] = hashlib.sha256(ord40 + fwshas[k]).digest()
    # 8 words at 0x20004000 = 16 bytes; four tail words
    cands['w16_19_img'] = b''.join(struct.pack('<H', got[r]) for r in (16, 17, 18, 19)) * 4
    if len(diagwords) == 4:
        d8 = b''.join(struct.pack('<H', diagwords[r]) for r in sorted(diagwords))
        cands['diag8_x4'] = d8 * 4
        cands['diag_last16_of_40'] = (ord40[24:40])
    for name, M in cands.items():
        if len(M) != 32:
            continue
        for fname, fsha in fwshas.items():
            K = hashlib.sha256(b'DIAL4-ENVELOPE' + b'\x00' + M + nonce + fsha + trsha).digest()
            pt = aesgcm.gcm_decrypt(K, enonce, ct, tag, aad)
            if pt is not None:
                hits += 1
                print('!!!!! HIT rec%d %s fw=%s -> %s' % (si, name, fname, pt))

print('total hits:', hits)
