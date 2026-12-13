import hashlib
import itertools
import struct
import sys
import zipfile

import t20
import t23
import rsa as rsamod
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
print('ct', len(ct), 'tag', tag.hex(), 'oaep', oaep_pt.hex())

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
lost_be = b''.join(w.to_bytes(2, 'big') for w in lw)
lost_rev = b''.join(reversed([w.to_bytes(2, 'little') for w in lw]))

hex5_opts = {
    'addr_len': struct.pack('<II', 0x20004000, 16),
    'len_addr': struct.pack('<II', 16, 0x20004000),
    'addr16': struct.pack('<Q', 0x20004000) + b'\x00' * 0,
    'zero': bytes(8),
}
hex5_opts['addr_only'] = struct.pack('<Q', 0x20004000)

hex4_opts = {'lost_le': lost_le, 'lost_be': lost_be, 'lost_rev': lost_rev, 'hint': hint,
             'M_lo': M[:16], 'M_hi': M[16:], 'zero': bytes(16), 'cid': cid}
hex2_opts = {'hint': hint, 'cid': cid, 'M_lo': M[:16], 'M_hi': M[16:],
             'lost_le': lost_le, 'zero': bytes(16)}
hex32_opts = {'M': M, 'trnonce': trnonce, 'trsha': trsha, 'fwsha': fwsha,
              'sessnonce': sessnonce, 'oaep': oaep_pt, 'sha_diag': sha_diag,
              'sesha': sesha, 'zero': bytes(32), 'hint2': hint * 2}

pre0 = b'DIAL6-OUTER\x00'

n = 0
best = None
for k2, h2 in hex2_opts.items():
    for k4, h4 in hex4_opts.items():
        for k5, h5 in hex5_opts.items():
            for k3, h3 in hex32_opts.items():
                if len(h3) != 32:
                    continue
                for k8, h8 in hex32_opts.items():
                    if len(h8) != 32:
                        continue
                    for k6, h6 in hex32_opts.items():
                        if len(h6) != 32:
                            continue
                        g = gate(h2, h3, h6, h4, h8)
                        sk = hashlib.sha256(pre0 + oaep_pt + h2 + h3 + sha_diag +
                                            h6 + g + h8).digest()
                        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                        n += 1
                        if tag_of(sk, nonce12, ct, aad) == tag:
                            print('HIT hex2=%s hex3=%s hex4=%s hex5=%s hex6=%s hex8=%s'
                                  % (k2, k3, k4, k5, k6, k8))
                            from aesgcm import gcm_decrypt
                            print(gcm_decrypt(sk, nonce12, ct, tag, aad))
                            sys.exit(0)
print('miss, tried', n)
