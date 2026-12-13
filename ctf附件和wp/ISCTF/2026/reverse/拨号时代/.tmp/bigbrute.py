"""超广域 brute：16B/32B/8B 三个槽位全排列，用 GCM tag 当 oracle。"""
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
sha_fw = sha(open(A + r'\assets\dsp_handler.bin', 'rb').read())
sha_so = sha(open(A + r'\lib\arm64-v8a\libdial.so', 'rb').read())
sha_dex = sha(open(A + r'\classes.dex', 'rb').read())
tr_sha = sha(tr)
z = zipfile.ZipFile(A + r'\assets\pool.snapshot')
skey = bytes.fromhex(z.read('session.key').decode().strip())
M = open(r'.tmp\M0.bin', 'rb').read()
bs = open(A + r'\assets\backup_session.bin', 'rb').read()

C16 = {'cap': cap, 'hint': hint, 'z16': b'\x00' * 16}
C32 = {'trn': tr[32:64], 'sen': se[16:48], 'trs': tr_sha, 'dts': sha_dt,
       'fw': sha_fw, 'so': sha_so, 'dex': sha_dex, 'key': skey, 'M': M,
       'sha_bs': sha(bs), 'z32': b'\x00' * 32}
C8 = {'op180_114': struct.pack('<II', 180, 114),
      'op199_114': struct.pack('<II', 199, 114),
      'op114_180': struct.pack('<II', 114, 180),
      'op199_114be': struct.pack('>II', 199, 114),
      'z8': b'\x00' * 8,
      'op180_114be': struct.pack('>II', 180, 114)}


def main():
    tried = 0
    for h2n, h2 in C16.items():
        for h4n, h4 in C16.items():
            for combo in itertools.permutations(sorted(C32), 3):
                h3, h6, h8 = (C32[k] for k in combo)
                try:
                    gate = gatelib.gate(h2, h3, h6, h4, h8)
                except Exception:
                    continue
                base = M + h2 + h3 + sha_dt + h6 + gate + h8
                for h5n, h5 in C8.items():
                    key = sha(b'DIAL6-OUTER\x00' + base)
                    aad = b'D6ENV\x00' + h4 + h5 + sha_dt
                    tried += 1
                    pt = aesgcm.gcm_decrypt(key, nonce, ct, tag, aad)
                    if pt:
                        print('*** HIT h2=%s h4=%s h3=%s h6=%s h8=%s h5=%s' %
                              (h2n, h4n, combo[0], combo[1], combo[2], h5n))
                        print('    pt =', pt)
                        return
    print('tried', tried, 'no hit')


if __name__ == '__main__':
    main()
