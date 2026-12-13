import struct, hashlib, zipfile, sys, itertools
sys.path.insert(0, '.')
import t23
from aesgcm import gcm_decrypt
from gcmtag import tag_of
from gatetest import gate
from t69 import enc, INV  # reuse

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
so = apk.read('lib/arm64-v8a/libdial.so')
dex = apk.read('classes.dex')
der = open('priv.der', 'rb').read()
d6o1 = open('d6o1.bin', 'rb').read()
oaep_pt = open('oaep_pt.bin', 'rb').read()
sha = lambda b: hashlib.sha256(b).digest()
sha_diag = sha(diag)
sha_der = sha(der)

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
w = struct.unpack('<10I', out40)
print('out40 words', [hex(x) for x in w])

nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]

# recover SRAM words per round
SR = {}
for (rnd, stim, port, cap) in OBS:
    SR[rnd] = INV[rnd][cap]
for (rnd, stim, port, cap) in DOBS:
    SR[rnd] = INV[rnd][cap]
SRAM = b''.join(struct.pack('<H', SR[r]) for r in range(24))
print('SRAM 48B =', SRAM.hex())

# inner d6o1
assert d6o1[:4] == b'D6O1'
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
p = 6 + rsalen + 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]
nonce12 = d6o1[6+rsalen:6+rsalen+12]
print('nonce', nonce12.hex(), 'ct', len(ct), 'tag', tag.hex())

S32 = {
    'M': M, 'M8': out40[8:40], 'SRAM0': SRAM[0:32], 'SRAM16': SRAM[16:48],
    'SRAM8': SRAM[8:40], 'SRAM4': SRAM[4:36], 'SRAM12': SRAM[12:44],
    'shaM': sha(M), 'shaM8': sha(out40[8:40]), 'shaSRAM': sha(SRAM),
    'zeros': bytes(32), 'snonce': se[16:48], 'trnonce': tr[32:64],
}
S16 = {
    'hint': hint, 'cid': cid, 'Mlo': M[:16], 'Mhi': M[16:],
    'lost': SRAM[32:48], 'SRAM0_16': SRAM[0:16], 'SRAM16_16': SRAM[16:32],
    'S1': sha(SRAM)[:16], 'S2': sha(SRAM)[16:],
}
NONCES = {'sess': se[16:48], 'tr': tr[32:64], 'M': M, 'sr': sha(SRAM), 'zero': bytes(32)}
H5 = {
    'json': struct.pack('<II', 180, 114),
    'tail': struct.pack('<II', w[8], w[9]),
    'swapped': struct.pack('<II', 114, 180),
}
tried = 0
for h5n, h5 in H5.items():
    for h2n, h2 in S16.items():
        for h4n, h4 in S16.items():
            for h3n, h3 in S32.items():
                for h6n, h6 in S32.items():
                    for nn, nb in NONCES.items():
                        h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h3)
                        g = gate(h2, h3, h6, h4, h8)
                        key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
                        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                        tried += 1
                        if tag_of(key, nonce12, ct, aad) == tag:
                            print('*** HIT', h5n, h2n, h4n, h3n, h6n, nn)
                            print(gcm_decrypt(key, nonce12, ct, tag, aad))
                            sys.exit(0)
print('tried', tried, 'no hit')
