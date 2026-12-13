"""再扩一批：含全零、single-source padding 到指定长度等。"""
import hashlib
import itertools
import struct
import sys
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import aesgcm
import gatelib

A = r'.tmp\apk'
sha = lambda b: hashlib.sha256(b).digest()

d = open(A + r'\assets\backup_session.bin', 'rb').read()
n = struct.unpack_from('<I', d, 8)[0]
es, off = [], 12
for _ in range(n):
    tl, sl = struct.unpack_from('<2I', d, off + 32)
    es.append((d[off:off + 16], d[off + 16:off + 32],
               d[off + 40:off + 40 + tl],
               d[off + 40 + tl:off + 40 + tl + sl]))
    off += 40 + tl + sl
cap, hint, tr, se = es[0]

env = open(r'.tmp\contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
o = 6 + rl
nonce = env[o:o + 12]
gl = struct.unpack_from('<H', env, o + 12)[0]
body = env[o + 14:o + 14 + gl]
ct, tag = body[:-16], body[-16:]

sha_dt = sha(open(A + r'\assets\diagnostic_trace.bin', 'rb').read())
tr_sha = sha(tr)
z = zipfile.ZipFile(A + r'\assets\pool.snapshot')
skey = bytes.fromhex(z.read('session.key').decode().strip())
M = open(r'.tmp\M0.bin', 'rb').read()

Z16 = b'\x00' * 16
Z32 = b'\x00' * 32
Z8 = b'\x00' * 8

c16 = {'cap': cap, 'hint': hint, 'z16': Z16}
c32 = {'trn': tr[32:64], 'sen': se[16:48], 'trs': tr_sha, 'dts': sha_dt,
       'key': skey, 'M': M, 'z32': Z32}
h5s = {'opseq': struct.pack('<II', 180, 114),
       'opseq_c7': struct.pack('<II', 0xC7, 114),
       'z8': Z8}

bases = []
for h2n, h4n in (('z16', 'z16'), ('cap', 'hint'), ('hint', 'cap'),
                 ('cap', 'z16'), ('z16', 'cap'), ('hint', 'z16'),
                 ('z16', 'hint')):
    bases.append((h2n, h4n))

tried = 0
for h2n, h4n in bases:
    h2, h4 = c16[h2n], c16[h4n]
    for combo in itertools.product(c32, repeat=3):
        h3, h6, h8 = (c32[k] for k in combo)
        try:
            gate = gatelib.gate(h2, h3, h6, h4, h8)
        except Exception:
            continue
        for h5n, h5 in h5s.items():
            key = sha(b'DIAL6-OUTER\x00' + M + h2 + h3 + sha_dt + h6 + gate + h8)
            aad = b'D6ENV\x00' + h4 + h5 + sha_dt
            tried += 1
            pt = aesgcm.gcm_decrypt(key, nonce, ct, tag, aad)
            if pt:
                print('*** HIT hex2=%s hex4=%s h3=%s h6=%s h8=%s h5=%s' %
                      (h2n, h4n, combo[0], combo[1], combo[2], h5n))
                print('    pt =', pt)
print('tried', tried)
