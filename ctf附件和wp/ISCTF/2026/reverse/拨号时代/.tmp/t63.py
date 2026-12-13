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
cid = hint = tr = se = pe = None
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
trsha = sha(tr)
fwsha = sha(fw)
sessha = sha(se[:pe])

nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
CAP = {r: c for (r, s, p, c) in OBS}
STIM = {r: s for (r, s, p, c) in OBS}
lost = [0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b]
lost16 = b''.join(struct.pack('<H', w) for w in lost)
lost20 = b''.join(struct.pack('<H', w) for w in [0x6326, 0xaae7, 0x0e4a, 0xdfe1])

# verify diag trace rounds 20..23 recovered
assert diag[:8] == b'D5HOLD\x00\x00'
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]

A16 = {
    'lost16': lost16,
    'lost20_23': lost20,
    'hint': hint,
    'cid': cid,
    'M0_16': M[:16],
    'M16_32': M[16:32],
    'se0_16': se[:16],
    'tr0_16': tr[:16],
    'trnonce16': trnonce[:16],
    'sessnonce16': sessnonce[:16],
    'zero16': bytes(16),
    'oaep0_16': oaep_pt[:16],
    'oaep16_32': oaep_pt[16:],
}
for r in range(4):
    pass
# also 16 bytes from captured values ordered by round
A16['cap_r16_23'] = b''.join(struct.pack('<H', CAP[r]) for r in range(16, 20))
A16['cap_r0_7'] = b''.join(struct.pack('<H', CAP[r]) for r in range(8))

N32 = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'fwsha': fwsha,
       'trsha': trsha, 'sessha': sessha, 'sha_diag': sha_diag, 'oaep': oaep_pt}

hex5 = struct.pack('<II', 180, 114).hex().encode()

assert d6o1[:4] == b'D6O1'
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
p = 6 + rsalen
nonce12 = d6o1[p:p + 12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p + clen - 16]; tag = d6o1[p + clen - 16:p + clen]

tried = hits = 0
for an, a in A16.items():
    if len(a) != 16:
        print('skip', an, len(a)); continue
    ahex = a.hex().encode()          # collect(a) = 32 ascii chars
    for nn, nb in N32.items():
        h8 = sha(b'D6PATCH\x00' + nb + sha_der + hint + ahex)
        for capn, h4 in (('cid', cid), ('hint', hint)):
            g = gate(hint, ahex, ahex, h4, h8)
            key = sha(b'DIAL6-OUTER\x00' + oaep_pt + hint + ahex + sha_diag + ahex + g + h8)
            aad = b'D6ENV\x00' + h4 + hex5 + sha_diag
            tried += 1
            if tag_of(key, nonce12, ct, aad) == tag:
                hits += 1
                print('*** HIT a=%s nonce=%s cap=%s' % (an, nn, capn))
                print(gcm_decrypt(key, nonce12, ct, tag, aad))
print('tried', tried, 'hits', hits)
