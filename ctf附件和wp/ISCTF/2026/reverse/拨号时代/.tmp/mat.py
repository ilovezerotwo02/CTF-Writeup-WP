"""把 rec0 的全部材料逐一打印，便于人工比对规格。"""
import hashlib
import struct
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

A = r'.tmp\apk'
d = open(A + r'\assets\backup_session.bin', 'rb').read()
n = struct.unpack_from('<I', d, 8)[0]
es, off = [], 12
for _ in range(n):
    tl, sl = struct.unpack_from('<2I', d, off + 32)
    es.append((d[off:off + 16], d[off + 16:off + 32],
               d[off + 40:off + 40 + tl],
               d[off + 40 + tl:off + 40 + tl + sl]))
    off += 40 + tl + sl

sha = lambda b: hashlib.sha256(b).digest()

for ri, (cap, hint, tr, se) in enumerate(es):
    i = se.find(b'ENV4')
    print('=== rec%d' % ri)
    print('  cap      =', cap.hex())
    print('  hint     =', hint.hex())
    print('  sess_len =', len(se), ' env4_at =', i)
    print('  se[0:16] =', se[:16].hex())
    print('  se[16:48]=', se[16:48].hex(), '(session nonce)')
    print('  se[48:80]=', se[48:80].hex(), '== sha(trace)?',
          se[48:80] == sha(tr))
    print('  se[80:96]=', se[80:96].hex())
    print('  endoff   =', struct.unpack_from('<I', se, 96)[0])
    print('  tr[0:8]  =', tr[:8])
    print('  tr[8:32] =', tr[8:32].hex())
    print('  tr[32:64]=', tr[32:64].hex(), '(trace nonce)')
    print('  tr[64:96]=', tr[64:96].hex())
    if i > 0:
        t = se[i:]
        ln = struct.unpack_from('<H', t, 16)[0]
        print('  ENV4 hdr =', t[:18].hex())
        print('  nonce12  =', t[4:16].hex())
        print('  ctlen    =', ln)
        print('  tag      =', t[18:34].hex())
        print('  ct[0:16] =', t[34:50].hex())
        print('  tail_len =', len(t), 'need =', 4 + 12 + 2 + 16 + ln)
