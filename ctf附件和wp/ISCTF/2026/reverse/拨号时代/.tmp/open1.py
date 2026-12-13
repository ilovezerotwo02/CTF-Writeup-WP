"""先用最简 key 候选 + AAD 变体试 D6O1 内层 GCM。"""
import hashlib
import struct
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')
import aesgcm

A = r'.tmp\apk'
sha = lambda b: hashlib.sha256(b).digest()
M2 = open(r'.tmp\M0.bin', 'rb').read()
env = open(r'.tmp\contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
rsa_ct = env[6:6 + rl]
o = 6 + rl
nonce = env[o:o + 12]
gl = struct.unpack_from('<H', env, o + 12)[0]
ct = env[o + 14:o + 14 + gl]
tag = b''  # tag 在 ct 末尾 16 字节里
body = env[o + 14:o + 14 + gl]
# Java doFinal 的密文 = ct||tag；这里 gl 就是 doFinal 长度
ct, tag = body[:-16], body[-16:]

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
sha_dt = sha(open(A + r'\assets\diagnostic_trace.bin', 'rb').read())
sess = se[:399]

keys = {
    'M2': M2,
    'sha(DIAL6OUTER0+M2)': sha(b'DIAL6-OUTER\x00' + M2),
    'sha(M2)': sha(M2),
    'sha(DIAL4+M2+...)': sha(b'DIAL4-ENVELOPE\x00' + M2),
}
aads = {
    'D6ENV0': b'D6ENV\x00',
    'D6ENV0+cap+hint+sha': b'D6ENV\x00' + cap + hint + sha_dt,
    'D6ENV0+hint+cap+sha': b'D6ENV\x00' + hint + cap + sha_dt,
    'D6ENV0+cap+opseq+sha': b'D6ENV\x00' + cap + struct.pack('<II', 180, 114) + sha_dt,
    'D6ENV0+hint+opseq+sha': b'D6ENV\x00' + hint + struct.pack('<II', 180, 114) + sha_dt,
    'none': b'',
}
hits = 0
for kn, k in keys.items():
    for an, aad in aads.items():
        pt = aesgcm.gcm_decrypt(k, nonce, ct, tag, aad)
        if pt:
            print('*** HIT key=%s aad=%s' % (kn, an))
            print('    pt =', pt)
            hits += 1
print('hits =', hits)
