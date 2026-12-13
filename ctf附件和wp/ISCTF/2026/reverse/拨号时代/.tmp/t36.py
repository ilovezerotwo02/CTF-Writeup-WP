import base64
import hashlib
import itertools
import json
import struct

import t20
import t23
from aesgcm import gcm_decrypt
import rsa as rsamod
import gatetest

z = None
import zipfile
apk = zipfile.ZipFile('../拨号时代.apk')
diag = apk.read('assets/diagnostic_trace.bin')
dsp = apk.read('assets/dsp_handler.bin')

privder = open('priv.der', 'rb').read()
key = rsamod.load_key(privder)
d6o1 = open('d6o1.bin', 'rb').read()
rsalen = struct.unpack('<H', d6o1[4:6])[0]
rsa_ct = d6o1[6:6 + rsalen]
nonce12 = d6o1[6 + rsalen:6 + rsalen + 12]
i = struct.unpack('<H', d6o1[6 + rsalen + 12:6 + rsalen + 14])[0]
body = d6o1[6 + rsalen + 14:]
oaep_pt, yy = rsamod.oaep_decrypt(key, rsa_ct)
print('oaep_pt', oaep_pt.hex(), 'y', yy)
sha_diag = hashlib.sha256(diag).digest()

cid, hint, tr, se = t20.RECS[0]
pe = struct.unpack('<I', se[96:100])[0]
ret, out40, _ = t23.run(se, hint, pe)
M = out40[:32]
trnonce = tr[32:64]
trsha = hashlib.sha256(tr).digest()
sessnonce = se[16:48]

# lost16 candidates: reverse-solved words
lost_words = [0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b]
lost16 = b''.join(w.to_bytes(2, 'little') for w in lost_words)

pcap = open('payload.bin', 'rb').read()
pcaptail = pcap[-32:]

c16 = {'cid': cid, 'hint': hint, 'lost16': lost16, 'zero16': bytes(16)}
c32 = {'M': M, 'trnonce': trnonce, 'trsha': trsha, 'sessnonce': sessnonce,
       'fwsha': hashlib.sha256(dsp).digest(), 'pcaptail': pcaptail}
c8 = {'l8a': lost16[:8], 'l8b': lost16[8:], 'pt8a': pcaptail[:8],
      'pt8b': pcaptail[8:16], 'M8': M[:8], 'tn8': trnonce[:8],
      'sn8': sessnonce[:8], 'sd8': sha_diag[:8], 'zero8': bytes(8)}

ct50 = body[:-16]
tag = body[-16:]
print('ct len', len(ct50), 'tag', tag.hex())

hits = []
n = 0
for (n2, v2), (n4, v4) in itertools.permutations(c16.items(), 2):
    gate = gatetest.gate(v2, bytes(32), bytes(32), v4, bytes(32))
    for n3, v3 in c32.items():
        for n6, v6 in c32.items():
            for n8, v8 in c32.items():
                for n5, v5 in c8.items():
                    g = gatetest.gate(v2, v3, v6, v4, v8)
                    sha2 = hashlib.sha256(b'DIAL6-OUTER\x00' + oaep_pt + v2 + v3 +
                                          sha_diag + v6 + g + v8).digest()
                    aad = b'D6ENV\x00' + v4 + v5 + sha_diag
                    pt = gcm_decrypt(sha2, nonce12, ct50, tag, aad)
                    n += 1
                    if pt is not None:
                        hits.append((n2, n3, n4, n5, n6, n8, pt))
                        print('HIT', n2, n3, n4, n5, n6, n8, pt)
print('tried', n, 'hits', len(hits))
