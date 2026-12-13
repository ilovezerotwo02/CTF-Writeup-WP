"""内层 GCM 的更宽候选：不依赖 gate 的 key 派生 + AAD 组合。"""
import hashlib
import itertools
import struct
import sys
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')
import aesgcm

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
sha_fw = sha(open(A + r'\assets\dsp_handler.bin', 'rb').read())
tr_sha = sha(tr)
z = zipfile.ZipFile(A + r'\assets\pool.snapshot')
skey = bytes.fromhex(z.read('session.key').decode().strip())
M = open(r'.tmp\M0.bin', 'rb').read()

parts = {'M': M, 'cap': cap, 'hint': hint, 'trn': tr[32:64],
         'sen': se[16:48], 'trs': tr_sha, 'dts': sha_dt, 'fw': sha_fw,
         'key': skey, 'opseq': struct.pack('<II', 180, 114)}

keys = {}
for r in (1, 2, 3):
    for combo in itertools.permutations(sorted(parts), r):
        keys['+'.join(combo)] = b''.join(parts[k] for k in combo)
keys['M'] = M
keys['sha(M)'] = sha(M)

aads = {
    'none': b'',
    'D6ENV0': b'D6ENV\x00',
    'D6ENV0+cap+hint+dts': b'D6ENV\x00' + cap + hint + sha_dt,
    'D6ENV0+hint+cap+dts': b'D6ENV\x00' + hint + cap + sha_dt,
    'D6ENV0+cap+opseq+dts': b'D6ENV\x00' + cap + struct.pack('<II', 180, 114) + sha_dt,
    'D6ENV0+hint+opseq+dts': b'D6ENV\x00' + hint + struct.pack('<II', 180, 114) + sha_dt,
    'cap+hint+dts': cap + hint + sha_dt,
}
hits = 0
for kn, kb in keys.items():
    for kn2 in ('raw', 'sha'):
        K = kb if kn2 == 'raw' else sha(kb)
        if len(K) not in (16, 24, 32):
            continue
        for an, aad in aads.items():
            pt = aesgcm.gcm_decrypt(K, nonce, ct, tag, aad)
            if pt:
                print('*** HIT key=%s(%s) aad=%s' % (kn, kn2, an))
                print('    pt =', pt)
                hits += 1
print('hits', hits, 'keys', len(keys))
