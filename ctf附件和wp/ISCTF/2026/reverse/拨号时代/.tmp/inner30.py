"""内层 D6O1：collect32 用「全文件 32 字节窗口」大池子扫。

思路：collect(key, state, nonce) 的返回值我们无法从字节码确定，但它是
32 字节材料，必然来自题目附件里某段真实字节。于是把全部附件的所有
32 字节窗口（步长 1）都当候选，配合 state16/material32/capture16 的
少数几个语义候选，做一次穷举。
"""
import hashlib
import itertools
import struct
import sys
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
import model93
from aesgcm import gcm_decrypt
from chain_all import parse_trace

A = r'.tmp\apk'
SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
GATE0 = bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
Z32 = b'\x00' * 32

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
trace0 = d[52:52 + tl0]
sess0 = d[52 + tl0:52 + tl0 + sl0]
t = parse_trace(trace0)
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
sha_diag = SHA(DIAG)
sha_priv = SHA(open('.tmp/priv.der', 'rb').read())
M_in = open('.tmp/Minner.bin', 'rb').read()
M_out = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')

obs = sorted(t['obs'], key=lambda x: x['rnd'])
st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN16 = struct.pack('<4I', *st)

blob = open('.tmp/legacy_blob.bin', 'rb').read()
env = open('.tmp/contents0.bin', 'rb').read()
zipenv = zipfile.ZipFile(A + r'\assets\pool.snapshot').read('envelope.d6o1')
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
nonce12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
ct, tg = body[:-16], body[-16:]

# ---------- collect32 大池 ----------
SRC = {
    'blob': blob, 'contents': env, 'd6se1': zipenv,
    'trace': trace0, 'sess': sess0, 'diag': DIAG,
    'bsess': d,
    'fw': open(A + r'\assets\dsp_handler.bin', 'rb').read(),
    'apk': open(A + r'\assets\classes.sig', 'rb').read(),
}
COL = {}
for nm, buf in SRC.items():
    for i in range(0, max(1, len(buf) - 31)):
        COL['%s@%d' % (nm, i)] = buf[i:i + 32]
# 加上 sha 派生
for nm, buf in list(SRC.items()):
    COL['sha_' + nm] = SHA(buf)
print('collect 候选 %d' % len(COL))

# 4 条记录打包（round+stim / round+known）
PK = lambda rows, k: b''.join(struct.pack('<II', r['rnd'], r[k]) for r in rows)
for i in range(len(obs) - 3):
    COL['obs4_%02d' % i] = PK(obs[i:i + 4], 'stim')
cal = sorted(t['cals'], key=lambda x: x['rnd'])
for i in range(len(cal) - 3):
    COL['cal4_%02d' % i] = PK(cal[i:i + 4], 'known')
COL = {k: v for k, v in COL.items() if len(v) == 32}
print('collect 候选（过滤后）%d' % len(COL))

P16 = {'chain': CHAIN16, 'hint': hint0, 'cap': cap0, 'tr32': trace0[32:48],
       'Mout0': M_out[:16], 'Min0': M_in[:16]}
P32 = {'Mout': M_out, 'Min': M_in, 'sha_tr': SHA(trace0), 'sha_diag': sha_diag}
P8 = {'199_114': struct.pack('<II', 199, 114),
      '180_114': struct.pack('<II', 180, 114)}
N32 = {'trn': t['nonce'], 'sha_tr': SHA(trace0)}

tried = hits = 0
for (ks, s16), (km, m32), (kc, c16), (kp, pk8), (kn, n32) in \
        itertools.product(P16.items(), P32.items(), [('cap', cap0)],
                          P8.items(), N32.items()):
    pctx = SHA(b'D6PATCH\x00' + n32 + sha_priv + s16 + b'')
    for kl, col32 in COL.items():
        pctx = SHA(b'D6PATCH\x00' + n32 + sha_priv + s16 + col32)
        g = gatelib.gate(s16, m32, col32, c16,
                         bytes(a ^ b for a, b in zip(pctx, GATE0)))
        key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag
                  + col32 + g + pctx)
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + c16 + pk8 + sha_diag)
        if pt is not None:
            hits += 1
            print('*** HIT st=%s mat=%s col=%s pack=%s n=%s' % (ks, km, kl, kp, kn))
            print(repr(pt))
            sys.stdout.flush()
print('tried=%d hits=%d' % (tried, hits))
