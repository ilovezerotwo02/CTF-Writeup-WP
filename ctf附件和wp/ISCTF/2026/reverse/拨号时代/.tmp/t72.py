import struct, hashlib, zipfile, sys
sys.path.insert(0, '.')
import t23
from aesgcm import gcm_decrypt
from gcmtag import tag_of
from gatetest import gate

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin')
so = apk.read('lib/arm64-v8a/libdial.so')
dex = apk.read('classes.dex')
cls_sig = apk.read('assets/classes.sig')
der = open('priv.der', 'rb').read()
d6o1 = open('d6o1.bin', 'rb').read()
oaep_pt = open('oaep_pt.bin', 'rb').read()
sha = lambda b: hashlib.sha256(b).digest()

cnt = struct.unpack_from('<I', arch, 8)[0]
off = 12
for i in range(cnt):
    _cid = arch[off:off+16]; _hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    _tr = arch[off+40:off+40+tl]; _se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl
    if i == 0:
        cid, hint, tr, se = _cid, _hint, _tr, _se
        pe = struct.unpack_from('<I', se, 96)[0]

ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28
M = out40[:32]
sha_diag = sha(diag)
sha_der = sha(der)
sessnonce = se[16:48]
trnonce = tr[32:64]

M32 = 0xffffffff


def enc(a, b):
    q = ((a * 0x24924925) & 0xffffffffffffffff) >> 32
    q = (q + ((a - q) >> 1)) & M32
    q >>= 2
    base = (a + q - q * 8) & M32
    A = (b * 0x9e37 + a * 0x6d2b + 0x1f3d) & M32
    v = ((A << ((base + 1) & 31)) & 0xfffe) | ((A & 0xffff) >> ((base ^ 0xf) & 31))
    v ^= 0xa73d
    if a & 1:
        v = ((v & 0xff) << 8) | ((v >> 8) & 0xff)
    return v & 0xffff


nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]
INV = {}
for r in set([e[0] for e in OBS] + [e[0] for e in DOBS]):
    INV[r] = {enc(r, x): x for x in range(0x10000)}
SR = {}
for (rnd, stim, port, cap) in OBS + DOBS:
    SR[rnd] = INV[rnd][cap]
SRAM = b''.join(struct.pack('<H', SR[r]) for r in range(24))

p = 6 + struct.unpack_from('<H', d6o1, 4)[0]
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]

# hex6 = pack of diag observations (rounds 20..23), round+stimulus each
h6pairs = b''.join(struct.pack('<II', d[0], d[1]) for d in DOBS)
h6pairs_rev = b''.join(struct.pack('<II', d[1], d[0]) for d in DOBS)
print('h6pairs', h6pairs.hex(), len(h6pairs))

H6 = {'diag': h6pairs, 'diagrev': h6pairs_rev}
# also 20 archive pairs is too long; add 4-arc-observation variants
for nm, order in (('arc4', OBS[:4]), ('arc4r', sorted(OBS, key=lambda x: x[0])[:4]),
                  ('arcLast4', OBS[-4:]), ('arcR16_19', [o for o in OBS if o[0] >= 16])):
    H6[nm] = b''.join(struct.pack('<II', o[0], o[1]) for o in order)
    H6[nm + '_rev'] = b''.join(struct.pack('<II', o[1], o[0]) for o in order)

C16 = {'hint': hint, 'cid': cid, 'sram_saved': SRAM[32:48], 'M0': M[:16], 'M1': M[16:],
       'sn0': sessnonce[:16], 'sn1': sessnonce[16:], 'tn0': trnonce[:16], 'tn1': trnonce[16:],
       'o40a': out40[0:16], 'o40b': out40[16:32], 'zero': bytes(16),
       'shas0': sha(SRAM)[:16], 'shas1': sha(SRAM)[16:], 'shaM0': sha(M)[:16], 'shaM1': sha(M)[16:]}
C32 = {'M': M, 'o40': out40[8:40], 'sram0': SRAM[0:32], 'sram8': SRAM[8:40], 'sram16': SRAM[16:48],
       'shaM': sha(M), 'shaS': sha(SRAM), 'sesha': sha(se[:pe]), 'trsha': sha(tr),
       'shader': sha_der, 'clssig': cls_sig, 'fwsha': sha(fw), 'sosha': sha(so), 'dexsha': sha(dex),
       'snonce': sessnonce, 'trnonce': trnonce, 'oaep': oaep_pt, 'zero': bytes(32),
       'sram_saved': SRAM[32:48] * 2}
NON = {'sess': sessnonce, 'tr': trnonce, 'M': M, 'shaS': sha(SRAM), 'shaM': sha(M),
       'saved2': SRAM[32:48] * 2, 'zero': bytes(32), 'sesha': sha(se[:pe])}
H5 = {'json': struct.pack('<II', 180, 114), 'sw': struct.pack('<II', 114, 180),
      'tail': struct.pack('<II', 0xc7, 0x72), 'zero': bytes(8)}

tried = 0
for h2n in ('hint', 'M0', 'M1', 'sram_saved'):
    h2 = C16[h2n]
    for h4n in ('cid', 'hint', 'sram_saved', 'M0', 'M1'):
        h4 = C16[h4n]
        for h5n, h5 in H5.items():
            for h3n, h3 in C32.items():
                for h6n, h6 in H6.items():
                    for nn, nb in NON.items():
                        h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h3)
                        g = gate(h2, h3, h6, h4, h8)
                        key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
                        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                        tried += 1
                        if tag_of(key, nonce12, ct, aad) == tag:
                            print('*** HIT h2=%s h4=%s h5=%s h3=%s h6=%s non=%s' % (h2n, h4n, h5n, h3n, h6n, nn))
                            print('PT:', gcm_decrypt(key, nonce12, ct, tag, aad))
                            sys.exit(0)
print('tried', tried, 'miss')
