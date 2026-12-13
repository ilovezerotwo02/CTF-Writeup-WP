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


def obs_list(tr):
    obsoff, = struct.unpack('<I', tr[28:32])
    nobs, = struct.unpack('<I', tr[12:16])
    items = []
    for i in range(nobs):
        o = obsoff + i * 16
        rnd, stim, port, cap, wd = struct.unpack('<IIIHH', tr[o:o + 16])
        val = None
        for b in range(0x10000):
            if enc(rnd, b) == cap:
                val = b
                break
        items.append((rnd, val, i))
    return items


recs = parse('apk/assets/backup_session.bin')
fw = open('apk/assets/dsp_handler.bin', 'rb').read()
so = open('apk/lib/arm64-v8a/libdial.so', 'rb').read()
fwshas = [('dsp', hashlib.sha256(fw).digest()), ('so', hashlib.sha256(so).digest()),
          ('both', hashlib.sha256(fw + so).digest())]
diagf = open('apk/assets/diagnostic_trace.bin', 'rb').read()
dw = {}
for i in range(4):
    o = 16 + i * 16
    rnd, stim, port, cap2, wd = struct.unpack('<IIIHH', diagf[o:o + 16])
    for b in range(0x10000):
        if enc(rnd, b) == cap2:
            dw[rnd] = b
            break

hits = 0
tried = 0
for si, (cid, hint, tr, se) in enumerate(recs):
    pe, = struct.unpack('<I', se[96:100])
    trsha = hashlib.sha256(tr).digest()
    nonce = tr[32:64]
    body = se[pe:]
    enonce = body[4:16]
    elen, = struct.unpack('<H', body[16:18])
    tag = body[18:34]
    ct = body[34:34 + elen]
    aads = [
        ('full', hashlib.sha256(se[:pe]).digest() + trsha + body[:18]),
        ('nosha', trsha + body[:18]),
        ('head', body[:18]),
        ('sesssha', hashlib.sha256(se[:pe]).digest()),
    ]
    items = obs_list(tr)
    wl_round = [w for r, w, i in sorted(items, key=lambda t: t[0])]
    wl_phys = [w for r, w, i in sorted(items, key=lambda t: t[2])]
    seqs = {
        'round': wl_round, 'phys': wl_phys,
        'round_rev': wl_round[::-1], 'phys_rev': wl_phys[::-1],
    }
    Ms = {}
    for sname, ws in seqs.items():
        for en, fmt in (('le', '<H'), ('be', '>H')):
            blob = b''.join(struct.pack(fmt, w) for w in ws)
            for k in range(0, 9):
                cand = blob[k:k + 32]
                if len(cand) == 32:
                    Ms['%s_%s_off%d' % (sname, en, k)] = cand
            Ms['%s_%s_sha' % (sname, en)] = hashlib.sha256(blob).digest()
            Ms['%s_%s_sha2' % (sname, en)] = hashlib.sha256(blob[:32]).digest()
    # with diag words appended
    wl_all = wl_round + [dw[r] for r in sorted(dw)]
    for en, fmt in (('le', '<H'), ('be', '>H')):
        blob = b''.join(struct.pack(fmt, w) for w in wl_all)
        for k in range(0, 17):
            if len(blob) - k >= 32:
                Ms['all24_%s_off%d' % (en, k)] = blob[k:k + 32]
        Ms['all24_%s_sha' % en] = hashlib.sha256(blob).digest()
    print('rec%d candidates=%d aads=%d' % (si, len(Ms), len(aads)))
    for mname, M in Ms.items():
        for fname, fsha in fwshas:
            K = hashlib.sha256(b'DIAL4-ENVELOPE' + b'\x00' + M + nonce + fsha + trsha).digest()
            for aname, aad in aads:
                tried += 1
                pt = aesgcm.gcm_decrypt(K, enonce, ct, tag, aad)
                if pt is not None:
                    hits += 1
                    print('!!!!! HIT rec%d M=%s fw=%s aad=%s -> %r' % (si, mname, fname, aname, pt))
print('tried', tried, 'hits', hits)
