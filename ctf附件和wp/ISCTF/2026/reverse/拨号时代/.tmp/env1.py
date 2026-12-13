import hashlib
import struct

import aesgcm

M32 = 0xffffffff


def rev16(w):
    return ((w & 0xff) << 8) | ((w >> 8) & 0xff)


def enc(a, b):
    """Firmware op 0xc7 encoder, verified 12/12 against calibration table."""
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
    assert sd[:8] == b'D5ARCH\0\0', sd[:8]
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
    return recs


def trace_words(tr):
    ncal, nobs, fit, bits = struct.unpack('<IIII', tr[8:24])
    caloff, obsoff = struct.unpack('<II', tr[24:32])
    got = {}
    for i in range(nobs):
        o = obsoff + i * 16
        rnd, stim, port, cap, wd = struct.unpack('<IIIHH', tr[o:o + 16])
        sol = None
        for b in range(0x10000):
            if enc(rnd, b) == cap:
                sol = b
                break
        got[rnd] = sol
    return ncal, nobs, fit, bits, got, tr[32:64]


def main():
    recs = parse('apk/assets/backup_session.bin')
    fw = open('apk/assets/dsp_handler.bin', 'rb').read()
    fwsha = hashlib.sha256(fw).digest()

    for idx, (cid, hint, tr, se) in enumerate(recs):
        ncal, nobs, fit, bits, got, nonce = trace_words(tr)
        print('=== rec%d cid=%s fit=%d nobs=%d nonce=%s' % (idx, cid.hex(), fit, nobs, nonce.hex()))
        ordered = b''.join(struct.pack('<H', got[r]) for r in range(nobs) if got[r] is not None)
        print('   decoded words (round order):', ordered.hex())
        pe, = struct.unpack('<I', se[96:100])
        trsha = hashlib.sha256(tr).digest()
        body = se[pe:]
        print('   payload_end=%d tail=%s' % (pe, body[:8]))

        cands = {
            'first16': ordered[:32],
            'last16': ordered[-32:],
            'all40sha': hashlib.sha256(ordered).digest(),
            'first16sha': hashlib.sha256(ordered[:32]).digest(),
        }
        for name, M in cands.items():
            for opname, opbytes in (('backup', b'backup'), ('', b'')):
                material = b'DIAL4-ENVELOPE' + b'\x00' + M + nonce + fwsha + trsha
                if opbytes:
                    material += opbytes
                K = hashlib.sha256(material).digest()
                enonce = body[4:16]
                elen, = struct.unpack('<H', body[16:18])
                tag = body[18:34]
                ct = body[34:34 + elen]
                aad = hashlib.sha256(se[:pe]).digest() + trsha + body[:18]
                key = K
                pt = aesgcm.gcm_decrypt(key, enonce, ct, tag, aad)
                if pt is not None:
                    print('   !!! MATCH %s/%s -> %s' % (name, opname, pt))
                else:
                    print('   try %-10s %-6s no' % (name, opname))


main()
