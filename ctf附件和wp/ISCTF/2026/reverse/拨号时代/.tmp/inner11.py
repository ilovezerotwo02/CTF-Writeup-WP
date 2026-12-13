"""按 relay.lua 语义锁定结构：hex8 = patchContext(key, state16, collect32, nonce32)。

Host.open(priv, hex2, hex3, hex4, hex5, hex6, hex7, hex8)
  hex2=state16  hex3=material32  hex4=capture_id16  hex5=pack(operation,sequence)
  hex6=collect32  hex7=D6O1  hex8=patchContext结果
gate(hex2, hex3, hex6, hex4, hex8)
key = sha256("DIAL6-OUTER\\0" + M + hex2 + hex3 + sha(diag) + hex6 + gate + hex8)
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

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
cl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + cl]
ct, tg = body[:-16], body[-16:]
M_in = open('.tmp/Minner.bin', 'rb').read()

obs = sorted(t0['obs'], key=lambda o: o['rnd'])
cals = sorted(t0['cals'], key=lambda o: o['rnd'])
st = list(struct.unpack('<4I', hint0))
STATES = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    STATES.append(struct.pack('<4I', *st))

# --- collect32 候选 ---
packo = lambda L: b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in L)
packc = lambda L: b''.join(struct.pack('<II', x['rnd'], x['known']) for x in L)
COLL = {
    'sha_o': SHA(packo(obs)),
    'sha_o_file': SHA(packo(t0['obs'])),
    'sha_oc': SHA(packo(obs) + packc(cals)),
    'sha_co': SHA(packc(cals) + packo(obs)),
    'sha_chain': SHA(b''.join(STATES)),
    'chain_end': STATES[-1],
    'sha_tr': SHA(trace0),
    'sha_sess': SHA(sess0),
}

# --- state16 候选 ---
S16 = {'hint': hint0, 'cap': cap0, 'sess0': sess0[0:16],
       'sess16': sess0[16:32], 'tr32': trace0[32:48]}
for i, s in enumerate(STATES):
    S16['st%d' % i] = s
S16 = {k: v for k, v in S16.items() if len(v) == 16}

# --- material32 候选 ---
MAT = {'Mout': bytes.fromhex(
          'df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044'),
       'Min': M_in, 'sha_tr': SHA(trace0), 'chain_end': STATES[-1],
       'sha_chain': SHA(b''.join(STATES)), 'skey': skey,
       'sha_o': COLL['sha_o'], 'zero': bytes(32)}
MAT = {k: v for k, v in MAT.items() if len(v) == 32}

NON = {'tr': t0['nonce'], 'sess': sess0[16:48], 'zero': bytes(32)}
COLL = {k: v for k, v in COLL.items() if len(v) == 32}
KEY = {'skey': skey, 'zero': bytes(32)}
H5 = {'op180': struct.pack('<II', 180, 114),
      'op199': struct.pack('<II', 199, 114)}

tried = hits = 0
for (nk, n32), (kk, kb), (k5, h5), (k2, h2), (k3, h3), (k6, h6) in itertools.product(
        NON.items(), KEY.items(), H5.items(), S16.items(), MAT.items(),
        COLL.items()):
    pc = SHA(b'D6PATCH\x00' + n32 + SHA(kb) + h2 + h6)
    g = gatelib.gate(h2, h3, h6, cap0, pc)
    key = SHA(b'DIAL6-OUTER\x00' + M_in + h2 + h3 + sha_diag + h6 + g + pc)
    tried += 1
    pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + cap0 + h5 + sha_diag)
    if pt is not None:
        hits += 1
        print('*** HIT nonce=%s key=%s h5=%s h2=%s h3=%s h6=%s'
              % (nk, kk, k5, k2, k3, k6), flush=True)
        print(pt.hex(), flush=True)
        print(pt.decode('utf-8', 'replace'), flush=True)
print('tried=%d hits=%d' % (tried, hits))
