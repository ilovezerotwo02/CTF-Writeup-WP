"""用 GCM tag 当 oracle，暴力 Host.open 的 6 个未知参数。"""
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
M = open(r'.tmp\M0.bin', 'rb').read()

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
i = se.find(b'ENV4')
t = se[i:]
nonce = t[4:16]
ln = struct.unpack_from('<H', t, 16)[0]
tag = t[18:34]
ct = t[34:34 + ln]
sess = se[:i]

DT = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
sha_dt = sha(DT)
tr_sha = sha(tr)
sess_nonce = se[16:48]
tr_nonce = tr[32:64]

# session.key 从 pool.snapshot 的 ZIP 里读；先试 .tmp 下是否已解出
try:
    import zipfile
    z = zipfile.ZipFile(r'.tmp\apk\assets\pool.snapshot')
    sk = bytes.fromhex(z.read('session.key').decode().strip())
    print('session.key =', sk.hex())
except Exception as exc:
    print('session.key load fail:', exc)
    sk = None

c32 = {'trn': tr_nonce, 'sen': sess_nonce, 'trs': tr_sha, 'dts': sha_dt}
if sk:
    c32['key'] = sk

hex5s = {
    'op-seq-le': struct.pack('<II', 180, 114),
    'op-seq-le-rev': struct.pack('<II', 114, 180),
    'op-seq-be': struct.pack('>II', 180, 114),
    'seq-op-le': struct.pack('<II', 114, 180),
}

hits = 0
for h2n, h2 in (('cap', cap), ('hint', hint)):
    h4 = hint if h2n == 'cap' else cap
    for combo in itertools.permutations(sorted(c32), 3):
        hex3, hex6, hex8 = (c32[k] for k in combo)
        try:
            gate = gatelib.gate(h2, hex3, hex6, h4, hex8)
        except Exception:
            continue
        for h5n, h5 in hex5s.items():
            key = sha(b'DIAL6-OUTER\x00' + M + h2 + hex3 + sha_dt + hex6 + gate + hex8)
            for aadn, aad in (('D6ENV', b'D6ENV\x00' + h4 + h5 + sha_dt),
                              ('D6ENV-u32', b'D6ENV\x00' + h4 + h5 + sha_dt)):
                pt = aesgcm.gcm_decrypt(key, nonce, ct, tag, aad)
                if pt:
                    print('*** HIT hex2=%s hex3=%s hex6=%s hex8=%s hex5=%s' %
                          (h2n, combo[0], combo[1], combo[2], h5n))
                    print('    pt =', pt)
                    hits += 1
    print('done hex2=%s, hits so far %d' % (h2n, hits))

print('total hits =', hits)
