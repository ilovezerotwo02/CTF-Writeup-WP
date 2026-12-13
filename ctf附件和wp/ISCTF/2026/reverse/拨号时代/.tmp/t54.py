import hashlib
import itertools
import struct
import sys
import zipfile

import t20
import t23
import rsa as rsamod
from aesgcm import gcm_decrypt
from gcmtag import tag_of
from gatetest import gate

apk = zipfile.ZipFile('../拨号时代.apk')
diag = apk.read('assets/diagnostic_trace.bin')
sha_diag = hashlib.sha256(diag).digest()

key = rsamod.load_key(open('priv.der', 'rb').read())
d6o1 = open('d6o1.bin', 'rb').read()
rsalen = struct.unpack('<H', d6o1[4:6])[0]
nonce12 = d6o1[6 + rsalen:6 + rsalen + 12]
body = d6o1[6 + rsalen + 14:]
oaep_pt, _ = rsamod.oaep_decrypt(key, d6o1[6:6 + rsalen])
ct, tag = body[:-16], body[-16:]
print('ct', len(ct), ct.hex())
print('tag', tag.hex())

cid, hint, tr, se = t20.RECS[0]
pe = struct.unpack('<I', se[96:100])[0]
ret, out40, _ = t23.run(se, hint, pe)
M = out40[:32]
trnonce = tr[32:64]
trsha = hashlib.sha256(tr).digest()
sessnonce = se[16:48]
sesha = hashlib.sha256(se[:pe]).digest()
lw = [0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b]
lost_le = b''.join(w.to_bytes(2, 'little') for w in lw)

T32 = {'sessnonce': sessnonce, 'trnonce': trnonce, 'trsha': trsha, 'M': M,
       'oaep': oaep_pt, 'sesha': sesha, 'sha_diag': sha_diag}
H16 = {'hint': hint, 'cid': cid, 'lost_le': lost_le, 'M_lo': M[:16], 'M_hi': M[16:]}
H5 = {'op_seq': struct.pack('<II', 180, 114),
      'seq_op': struct.pack('<II', 114, 180),
      'dl_op_seq': None}

pre0 = b'DIAL6-OUTER\x00'
hits = 0
# hex5 fixed to op||seq ; hex2/hex4 from H16 ; hex3/hex6/hex8 = 3 distinct picks from T32
for h5n, h5 in H5.items():
    if h5 is None:
        continue
    for h2n, h2 in H16.items():
        for h4n, h4 in H16.items():
            aad = b'D6ENV\x00' + h4 + h5 + sha_diag
            for names in itertools.permutations(T32.keys(), 3):
                h3, h6, h8 = T32[names[0]], T32[names[1]], T32[names[2]]
                g = gate(h2, h3, h6, h4, h8)
                sk = hashlib.sha256(pre0 + oaep_pt + h2 + h3 + sha_diag +
                                    h6 + g + h8).digest()
                if tag_of(sk, nonce12, ct, aad) == tag:
                    print('HIT hex5=%s hex2=%s hex4=%s hex3=%s hex6=%s hex8=%s'
                          % (h5n, h2n, h4n) + str(names))
                    print(gcm_decrypt(sk, nonce12, ct, tag, aad))
                    sys.exit(0)
                hits += 1
print('miss', hits)
