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
so = apk.read('lib/arm64-v8a/libdial.so')
csig = apk.read('assets/classes.sig')
sha_diag = hashlib.sha256(diag).digest()
fwsha = hashlib.sha256(dsp).digest()
sosha = hashlib.sha256(so).digest()

key = rsamod.load_key(open('priv.der', 'rb').read())
der = open('priv.der', 'rb').read()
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

n_bytes = key['n'].to_bytes(256, 'big')
d_bytes = key['d'].to_bytes(256, 'big')

H16 = [('hint', hint), ('cid', cid), ('lost_le', lost_le), ('M_lo', M[:16]),
       ('M_hi', M[16:]), ('tn_lo', trnonce[:16]), ('sn_lo', sessnonce[:16]),
       ('zero', bytes(16)), ('t8x2', tail8 * 2), ('se0_16', se[0:16]),
       ('tr0_16', tr[0:16]), ('diag0_16', diag[0:16]), ('pt8x2', ptail[8:16] * 2)]

H32 = [('M', M), ('trnonce', trnonce), ('sessnonce', sessnonce), ('trsha', trsha),
       ('fwsha', fwsha), ('oaep', oaep_pt), ('sha_diag', sha_diag), ('sesha', sesha),
       ('ptail', ptail), ('csig', csig), ('sosha', sosha),
       ('dsp0_32', dsp[0:32]), ('so0_32', so[0:32]), ('diag0_32', diag[0:32]),
       ('diag16_48', diag[16:48]), ('se0_32', se[0:32]), ('se64_96', se[64:96]),
       ('out40_8_40', out40[8:40]), ('sha_der', hashlib.sha256(der).digest()),
       ('sha_pcap', hashlib.sha256(pcap).digest()),
       ('n0_32', n_bytes[:32]), ('nlast32', n_bytes[-32:]),
       ('d0_32', d_bytes[:32]), ('dlast32', d_bytes[-32:]),
       ('tr64_96', tr[64:96])]

H5 = [('tail8', tail8), ('op_seq', struct.pack('<II', 180, 114)),
      ('addr_len', struct.pack('<II', 0x20004000, 16)),
      ('len_addr', struct.pack('<II', 16, 0x20004000)),
      ('dialkey6', b'DIALKEY6'), ('d4trace', b'D4TRACE\0'),
      ('diag0_8', diag[0:8]), ('se96_104', se[96:104])]

pre0 = b'DIAL6-OUTER\x00'
n = 0
# fix hex2=hint, hex4=lost_le first (most likely pair), sweep hex5 and the three 32B slots
for h2n, h2 in [('hint', hint), ('lost_le', lost_le), ('cid', cid), ('M_lo', M[:16])]:
    for h4n, h4 in [('lost_le', lost_le), ('hint', hint), ('t8x2', tail8 * 2),
                    ('M_lo', M[:16]), ('cid', cid)]:
        for k5, h5 in H5:
            aad = b'D6ENV\x00' + h4 + h5 + sha_diag
            for k3, h3 in H32:
                for k6, h6 in H32:
                    for k8, h8 in H32:
                        g = gate(h2, h3, h6, h4, h8)
                        sk = hashlib.sha256(pre0 + oaep_pt + h2 + h3 + sha_diag +
                                            h6 + g + h8).digest()
                        n += 1
                        if tag_of(sk, nonce12, ct, aad) == tag:
                            print('HIT hex5=%s hex2=%s hex4=%s hex3=%s hex6=%s hex8=%s'
                                  % (k5, h2n, h4n, k3, k6, k8), flush=True)
                            print(gcm_decrypt(sk, nonce12, ct, tag, aad))
                            sys.exit(0)
                        if n % 100000 == 0:
                            print('...', n, k5, h2n, h4n, k3, k6, k8, flush=True)
print('miss', n)
