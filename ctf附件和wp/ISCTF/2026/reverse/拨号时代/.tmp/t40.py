import hashlib
import itertools
import struct
import sys
import zipfile

import t20
import t23
import rsa as rsamod
from aesgcm import gcm_decrypt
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
pcap = open('payload.bin', 'rb').read()
ptail = pcap[-32:]
lost = b''.join(w.to_bytes(2, 'little') for w in
                [0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b])

P16 = {'cid': cid, 'hint': hint, 'lost': lost, 'M_lo': M[:16], 'M_hi': M[16:],
       'tn_lo': trnonce[:16], 'tn_hi': trnonce[16:], 'sn_lo': sessnonce[:16],
       'sn_hi': sessnonce[16:], 'sd_lo': sha_diag[:16], 'sd_hi': sha_diag[16:],
       'z16': bytes(16)}
P32 = {'M': M, 'trnonce': trnonce, 'sessnonce': sessnonce, 'trsha': trsha,
       'fwsha': fwsha, 'sha_diag': sha_diag, 'oaep': oaep_pt, 'ptail': ptail,
       'sesha': sesha, 'z32': bytes(32)}
P8 = {'lost_lo': lost[:8], 'lost_hi': lost[8:], 'ptail_lo': ptail[:8],
      'ptail_hi': ptail[8:16], 'M_lo8': M[:8], 'M_hi8': M[24:], 'tn8': trnonce[:8],
      'sn8': sessnonce[:8], 'sd8': sha_diag[:8], 'z8': bytes(8),
      'cid8': cid[:8], 'hint8': hint[:8], 'oaep8': oaep_pt[:8]}

print('ct len', len(ct), 'tag', tag.hex())
n = 0
for (k2, v2), (k4, v4) in itertools.permutations(P16.items(), 2):
    for (k3, v3), (k6, v6), (k8, v8) in itertools.permutations(P32.items(), 3):
        g = gate(v2, v3, v6, v4, v8)
        pre = hashlib.sha256(b'DIAL6-OUTER\x00' + oaep_pt + v2 + v3 + sha_diag +
                             v6 + g + v8).digest()
        for k5, v5 in P8.items():
            aad = b'D6ENV\x00' + v4 + v5 + sha_diag
            pt = gcm_decrypt(pre, nonce12, ct, tag, aad)
            n += 1
            if pt is not None:
                print('HIT hex2=%s hex3=%s hex4=%s hex5=%s hex6=%s hex8=%s' % (k2, k3, k4, k5, k6, k8))
                print('PLAINTEXT:', pt)
                sys.exit(0)
print('miss, tried', n)
