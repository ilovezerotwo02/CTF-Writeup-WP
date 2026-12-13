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
sessnonce = se[16:48]
trnonce = tr[32:64]

nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
CAP = {r: c for (r, s, p, c) in OBS}
STIM = {r: s for (r, s, p, c) in OBS}
lost = [0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b]
lost16 = b''.join(struct.pack('<H', w) for w in lost)

DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]

A32 = {
    'lost16_x2': lost16 + lost16,
    'lost_padded': lost16 + bytes(16),
    'caps16_le': b''.join(struct.pack('<H', CAP[r]) for r in range(16)),
    'caps0_15_pad': b''.join(struct.pack('<H', CAP[r]) for r in range(16)) + bytes(16),
    'rec16x2': lost16 + lost16,
    'diag_stim': b''.join(struct.pack('<II', r, s) for (r, s, p, c) in DOBS),
    'diag_cap': b''.join(struct.pack('<II', r, c) for (r, s, p, c) in DOBS),
    'diag_stim_cap': b''.join(struct.pack('<IIII', r, s, p, c) for (r, s, p, c) in DOBS)[:32],
    'M': M,
    'sessnonce': sessnonce,
    'trnonce': trnonce,
    'oaep': oaep_pt,
    'tr0_32': tr[:32],
    'se0_32': se[:32],
    'zero32': bytes(32),
}
# 16 rounds of captured from archive in round order (16 u16=32 bytes)
A32['cap_rounds16'] = b''.join(struct.pack('<H', CAP[r]) for r in range(16))
A32['lost_str'] = lost16 + b''.join(struct.pack('<H', CAP[r]) for r in range(16, 20))
A32['lost_mix'] = lost16 + b''.join(struct.pack('<H', CAP[r]) for r in range(8))

hex5 = struct.pack('<II', 180, 114).hex().encode()

assert d6o1[:4] == b'D6O1'
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
p = 6 + rsalen
nonce12 = d6o1[p:p + 12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p + clen - 16]; tag = d6o1[p + clen - 16:p + clen]

h3 = M
tried = hits = 0
for an, a in A32.items():
    if len(a) != 32:
        print('skip', an, len(a)); continue
    h6 = a
    for nn, nb in (('sess', sessnonce), ('tr', trnonce),
                   ('M', M), ('fwsha', sha(fw)), ('trsha', sha(tr))):
        h8 = sha(b'D6PATCH\x00' + nb + sha_der + hint + a)
        for capn, h4 in (('cid', cid), ('hint', hint), ('M0', M[:16]), ('lost16', lost16)):
            g = gate(hint, h3, h6, h4, h8)
            key = sha(b'DIAL6-OUTER\x00' + oaep_pt + hint + h3 + sha_diag + h6 + g + h8)
            aad = b'D6ENV\x00' + h4 + hex5 + sha_diag
            tried += 1
            if tag_of(key, nonce12, ct, aad) == tag:
                hits += 1
                print('*** HIT a=%s nonce=%s cap=%s' % (an, nn, capn))
                print(gcm_decrypt(key, nonce12, ct, tag, aad))
print('tried', tried, 'hits', hits)
