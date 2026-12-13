"""内层 D6O1：修正 patchContext 摘要顺序后重扫。

Host.patchContext(key, hex2, hex3, hex4) 要求 hex2=16, hex3=32, hex4=32
  返回 sha("D6PATCH\\0", hex4, sha(key), hex2, hex3)
relay: patch_context(rec.key, rec.state, collectResult, rec.nonce)
  => hex2=rec.state(16)，hex3=rec.nonce(32)，hex4=collectResult(32)
  => patchCtx = sha("D6PATCH\\0" + collect32 + sha(key) + state16 + nonce32)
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

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
trace0, sess0 = d[52:52 + tl0], d[52 + tl0:52 + tl0 + sl0]
t0 = parse_trace(trace0)
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
sha_diag = SHA(DIAG)
skey = bytes.fromhex(zipfile.ZipFile(
    A + r'\assets\pool.snapshot').read('session.key').decode().strip())
priv = open('.tmp/priv.der', 'rb').read()

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
cl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + cl]
ct, tg = body[:-16], body[-16:]
M_in = open('.tmp/Minner.bin', 'rb').read()
M_out = bytes.fromhex(
    'df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')

obs = sorted(t0['obs'], key=lambda o: o['rnd'])
st = list(struct.unpack('<4I', hint0))
STATES = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    STATES.append(struct.pack('<4I', *st))

PO = b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in obs)
holds = []
for i in range(struct.unpack_from('<I', DIAG, 8)[0]):
    r, sm, po, ca, w = struct.unpack_from('<IIIHH', DIAG, 16 + 16 * i)
    holds.append({'rnd': r, 'stim': sm})
PH = b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in holds)

S16 = {'hint': hint0, 'cap': cap0, 'sess0': sess0[0:16],
       'sess16': sess0[16:32], 'tr32': trace0[32:48]}
for i, s in enumerate(STATES):
    S16['st%d' % i] = s
S16 = {k: v for k, v in S16.items() if len(v) == 16}

M32 = {'Mout': M_out, 'Min': M_in, 'sha_tr': SHA(trace0),
       'skey': skey, 'sha_chain': SHA(b''.join(STATES)),
       'sha_sess': SHA(sess0), 'zero': bytes(32)}
M32 = {k: v for k, v in M32.items() if len(v) == 32}

C32 = {'hold4': PH, 'sha_hold4': SHA(PH), 'obs_head': PO[:32],
       'obs_tail': PO[-32:], 'sha_obs': SHA(PO), 'sha_chain': SHA(b''.join(STATES)),
       'sha_tr': SHA(trace0), 'chain_end_dup': STATES[-1] * 2}
C32 = {k: v for k, v in C32.items() if len(v) == 32}

K32 = {'skey': skey, 'priv': priv, 'sha_priv': SHA(priv), 'sha_skey': SHA(skey)}
N32 = {'tr': t0['nonce'], 'sess': sess0[16:48], 'zero': bytes(32)}
A16 = {'cap': cap0, 'sess0': sess0[0:16], 'hint': hint0}
H5 = {'180_114': struct.pack('<II', 180, 114),
      '199_114': struct.pack('<II', 199, 114),
      '180_0': struct.pack('<II', 180, 0),
      '199_0': struct.pack('<II', 199, 0)}

tried = hits = 0
for (k2, h2), (k3, h3), (k6, h6), (kk, kb), (nk, n32), (k4, h4), (k5, h5) in itertools.product(
        S16.items(), M32.items(), C32.items(), K32.items(), N32.items(),
        A16.items(), H5.items()):
    pc = SHA(b'D6PATCH\x00' + h6 + SHA(kb) + h2 + n32)
    g = gatelib.gate(h2, h3, h6, h4, pc)
    key = SHA(b'DIAL6-OUTER\x00' + M_in + h2 + h3 + sha_diag + h6 + g + pc)
    tried += 1
    pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + h4 + h5 + sha_diag)
    if pt is not None:
        hits += 1
        print('*** HIT st=%s mat=%s col=%s k=%s n=%s cap=%s h5=%s'
              % (k2, k3, k6, kk, nk, k4, k5), flush=True)
        print(pt.hex(), flush=True)
        print(pt.decode('utf-8', 'replace'), flush=True)
print('tried=%d hits=%d' % (tried, hits))
