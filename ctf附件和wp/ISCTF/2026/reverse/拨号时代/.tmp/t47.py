import hashlib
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
dsp = apk.read('assets/dsp_handler.bin')
sha_diag = hashlib.sha256(diag).digest()
fwsha = hashlib.sha256(dsp).digest()

key = rsamod.load_key(open('priv.der', 'rb').read())
d6o1 = open('d6o1.bin', 'rb').read()
rsalen = struct.unpack('<H', d6o1[4:6])[0]
rsa_ct = d6o1[6:6 + rsalen]
nonce12 = d6o1[6 + rsalen:6 + rsalen + 12]
body = d6o1[6 + rsalen + 14:]
oaep_pt, _ = rsamod.oaep_decrypt(key, rsa_ct)
ct, tag = body[:-16], body[-16:]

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

H16 = [('cid', cid), ('hint', hint), ('M_lo', M[:16]), ('lost_le', lost_le),
       ('sn_lo', sessnonce[:16]), ('tn_lo', trnonce[:16])]
H32 = [('M', M), ('trnonce', trnonce), ('sessnonce', sessnonce), ('trsha', trsha),
       ('fwsha', fwsha), ('oaep', oaep_pt), ('sha_diag', sha_diag), ('sesha', sesha)]
H5 = [('op_seq', struct.pack('<II', 180, 114)),
      ('seq_op', struct.pack('<II', 114, 180)),
      ('addr_len', struct.pack('<II', 0x20004000, 16)),
      ('len_addr', struct.pack('<II', 16, 0x20004000)),
      ('addr_only', struct.pack('<Q', 0x20004000)),
      ('zero', bytes(8))]

pre0 = b'DIAL6-OUTER\x00'
n = 0
for k5, h5 in H5:
    aadfix = b'D6ENV\x00'
    for k2, h2 in H16:
        for k4, h4 in H16:
            aad46 = aadfix + h4 + h5 + sha_diag
            for k3, h3 in H32:
                for k6, h6 in H32:
                    for k8, h8 in H32:
                        g = gate(h2, h3, h6, h4, h8)
                        sk = hashlib.sha256(pre0 + oaep_pt + h2 + h3 + sha_diag +
                                            h6 + g + h8).digest()
                        n += 1
                        if tag_of(sk, nonce12, ct, aad46) == tag:
                            print('HIT hex5=%s hex2=%s hex4=%s hex3=%s hex6=%s hex8=%s'
                                  % (k5, k2, k4, k3, k6, k8))
                            print(gcm_decrypt(sk, nonce12, ct, tag, aad46))
                            sys.exit(0)
print('miss, tried', n)
