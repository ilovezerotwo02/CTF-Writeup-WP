import hashlib
import struct
import sys
import zipfile

import t20
import t23
import rsa as rsamod
from aesgcm import gcm_decrypt

apk = zipfile.ZipFile('../拨号时代.apk')
diag = apk.read('assets/diagnostic_trace.bin')
dsp = apk.read('assets/dsp_handler.bin')
sha_diag = hashlib.sha256(diag).digest()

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
tail8 = out40[32:40]
trnonce = tr[32:64]
trsha = hashlib.sha256(tr).digest()
sessnonce = se[16:48]
sesha = hashlib.sha256(se[:pe]).digest()
pcap = open('../backup_transfer.pcap', 'rb').read()
p = 82
dl = struct.unpack('<I', pcap[p + 8:p + 12])[0]
ptail = pcap[p + 12 + dl:p + 12 + dl + 32]
lw = [0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b]
lost_le = b''.join(w.to_bytes(2, 'little') for w in lw)

keys = {
    'oaep': oaep_pt,
    'sha_oaep': hashlib.sha256(oaep_pt).digest(),
    'M': M,
    'sha_M': hashlib.sha256(M).digest(),
    'out40_tail': out40[8:40],
    'trnonce': trnonce,
    'fwsha': hashlib.sha256(dsp).digest(),
    'sha_diag': sha_diag,
    'ptail': ptail,
}
H16 = {'hint': hint, 'cid': cid, 'lost_le': lost_le, 'M_lo': M[:16], 'M_hi': M[16:],
       'tn_lo': trnonce[:16], 'sn_lo': sessnonce[:16], 'zero': bytes(16),
       't8x2': tail8 * 2}
H5 = {'tail8': tail8, 'op_seq': struct.pack('<II', 180, 114),
      'addr_len': struct.pack('<II', 0x20004000, 16),
      'dialkey6': b'DIALKEY6', 'd4trace': b'D4TRACE\0',
      'calobs': struct.pack('<II', 12, 20), 'fitbits': struct.pack('<II', 16, 128)}

n = 0
for kn, k in keys.items():
    for a3, a3v in [('none', b''), ('d6env', b'D6ENV\x00'),
                    ('d6env_sd', b'D6ENV\x00' + sha_diag)]:
        for h4n, h4 in H16.items():
            for h5n, h5 in H5.items():
                aadv = a3v
                if a3 == 'd6env':
                    aadv = b'D6ENV\x00' + h4 + h5 + sha_diag
                r = gcm_decrypt(k, nonce12, ct, tag, aadv)
                n += 1
                if r:
                    print('HIT key=%s aad=%s hex4=%s hex5=%s' % (kn, a3, h4n, h5n))
                    print(r)
                    sys.exit(0)
print('miss', n)
