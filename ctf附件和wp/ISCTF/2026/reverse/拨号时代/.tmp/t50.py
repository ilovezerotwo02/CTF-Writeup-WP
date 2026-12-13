import hashlib
import io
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
csig = apk.read('assets/classes.sig')
sha_diag = hashlib.sha256(diag).digest()
fwsha = hashlib.sha256(dsp).digest()

pool = zipfile.ZipFile(io.BytesIO(apk.read('assets/pool.snapshot')))
skey = bytes.fromhex(pool.read('session.key').decode('ascii').strip())

# pcap: locate payload tail 32 bytes
pcap = open('../backup_transfer.pcap', 'rb').read()
# payload starts at 54+20+8 = 82, magic DIALKEY6 + u32 len + der + 32
p = 82
assert pcap[p:p + 8] == b'DIALKEY6', pcap[p:p + 8]
dl = struct.unpack('<I', pcap[p + 8:p + 12])[0]
ptail = pcap[p + 12 + dl:p + 12 + dl + 32]
print('ptail', ptail.hex(), len(ptail))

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
lw = [0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b]
lost_le = b''.join(w.to_bytes(2, 'little') for w in lw)

H16A = [('cid', cid), ('hint', hint), ('M_lo', M[:16]), ('pt_lo', ptail[:16]),
        ('pt_hi', ptail[16:]), ('sk_lo', skey[:16]), ('cs_lo', csig[:16]),
        ('t8x2', tail8 * 2)]
H16B = [('lost', lost_le), ('hint', hint), ('cid', cid), ('M_lo', M[:16]),
        ('M_hi', M[16:]), ('pt_lo', ptail[:16]), ('sk_lo', skey[:16])]
H32 = [('M', M), ('ptail', ptail), ('sessnonce', sessnonce), ('trnonce', trnonce),
       ('trsha', trsha), ('fwsha', fwsha), ('sha_diag', sha_diag), ('sesha', sesha),
       ('skey', skey), ('csig', csig), ('oaep', oaep_pt)]
H5 = [('tail8', tail8), ('op_seq', struct.pack('<II', 180, 114)),
      ('addr_len', struct.pack('<II', 0x20004000, 16)),
      ('dialkey6', b'DIALKEY6'), ('pt_0_8', ptail[:8]), ('sd_0_8', sha_diag[:8])]

pre0 = b'DIAL6-OUTER\x00'
n = 0
for k5, h5 in H5:
    for k2, h2 in H16A:
        for k4, h4 in H16B:
            aad = b'D6ENV\x00' + h4 + h5 + sha_diag
            for k3, h3 in H32:
                for k6, h6 in H32:
                    for k8, h8 in H32:
                        g = gate(h2, h3, h6, h4, h8)
                        sk = hashlib.sha256(pre0 + oaep_pt + h2 + h3 + sha_diag +
                                            h6 + g + h8).digest()
                        n += 1
                        if n % 50000 == 0:
                            print('...', n, k5, k2, k4, k3, k6, k8, flush=True)
                        if tag_of(sk, nonce12, ct, aad) == tag:
                            print('HIT hex5=%s hex2=%s hex4=%s hex3=%s hex6=%s hex8=%s'
                                  % (k5, k2, k4, k3, k6, k8))
                            print(gcm_decrypt(sk, nonce12, ct, tag, aad))
                            sys.exit(0)
print('miss, tried', n)
