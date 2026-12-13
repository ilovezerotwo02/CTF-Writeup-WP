"""按 Host.open 的精确公式，穷举 6 个参数的所有合理取源。"""
import hashlib
import itertools
import struct
import sys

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
rsa_ct = env[6:6 + rl]
o = 6 + rl
nonce = env[o:o + 12]
gl = struct.unpack_from('<H', env, o + 12)[0]
body = env[o + 14:o + 14 + gl]
ct, tag = body[:-16], body[-16:]

sha_dt = sha(open(A + r'\assets\diagnostic_trace.bin', 'rb').read())
tr_sha = sha(tr)
import zipfile
z = zipfile.ZipFile(A + r'\assets\pool.snapshot')
skey = bytes.fromhex(z.read('session.key').decode().strip())
M = open(r'.tmp\M0.bin', 'rb').read()

c16 = {'cap': cap, 'hint': hint}
c32 = {'trn': tr[32:64], 'sen': se[16:48], 'trs': tr_sha, 'dts': sha_dt,
       'key': skey}

hex5s = {
    'opseq_le(180,114)': struct.pack('<II', 180, 114),
    'opseq_le(114,180)': struct.pack('<II', 114, 180),
    'opseq_le(0xc7,114)': struct.pack('<II', 0xC7, 114),
    'seq114be32+0': struct.pack('>II', 114, 180),
    'zeros8': b'\x00' * 8,
}

hits = 0
tried = 0
for h2n in c16:
    for h4n in c16:
        for combo in itertools.permutations(sorted(c32), 3):
            h3, h6, h8 = (c32[k] for k in combo)
            try:
                gate = gatelib.gate(c16[h2n], h3, h6, c16[h4n], h8)
            except Exception:
                continue
            for h5n, h5 in hex5s.items():
                key = sha(b'DIAL6-OUTER\x00' + M + c16[h2n] + h3 + sha_dt + h6 + gate + h8)
                aad = b'D6ENV\x00' + c16[h4n] + h5 + sha_dt
                tried += 1
                pt = aesgcm.gcm_decrypt(key, nonce, ct, tag, aad)
                if pt:
                    print('*** HIT hex2=%r hex4=%r hex3=%s hex6=%s hex8=%s hex5=%s' %
                          (h2n, h4n, combo[0], combo[1], combo[2], h5n))
                    print('    pt =', pt)
                    hits += 1
print('tried', tried, 'hits', hits)
