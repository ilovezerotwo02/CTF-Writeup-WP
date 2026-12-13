"""collect() = table.concat(pack('<I4I4', round, stimulus) × 4) = 32B，
对应 diagnostic_trace.bin 的 4 条 hold 观测；patchContext 的 key 用 priv.der。"""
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

# --- D5HOLD 4 条 ---
assert DIAG[:6] == b'D5HOLD'
cnt, start = struct.unpack_from('<2I', DIAG, 8)
holds = []
for i in range(cnt):
    r, st, po, cap, w = struct.unpack_from('<IIIHH', DIAG, 16 + 16 * i)
    holds.append({'rnd': r, 'stim': st, 'port': po, 'cap': cap, 'w': w})
print('holds', holds, flush=True)

obs = sorted(t0['obs'], key=lambda o: o['rnd'])
st = list(struct.unpack('<4I', hint0))
STATES = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    STATES.append(struct.pack('<4I', *st))

P = lambda L: b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in L)
COLL = {
    'hold4': P(holds),
    'hold4_be': b''.join(struct.pack('>II', x['rnd'], x['stim']) for x in holds),
    'obs4_tail': P(obs[-4:]),
    'obs4_head': P(obs[:4]),
    'obs_all': P(obs),
    'sha_hold4': SHA(P(holds)),
    'sha_obs': SHA(P(obs)),
}
COLL = {k: v for k, v in COLL.items() if len(v) in (32, 8, 160, 32)}

S16 = {'hint': hint0, 'cap': cap0, 'sess0': sess0[0:16],
       'sess16': sess0[16:32], 'tr32': trace0[32:48],
       'st20': STATES[-1]}
MAT = {'Min': M_in, 'Mout': M_out, 'sha_tr': SHA(trace0),
       'skey': skey, 'sha_chain': SHA(b''.join(STATES)), 'zero': bytes(32)}
MAT = {k: v for k, v in MAT.items() if len(v) == 32}
S16 = {k: v for k, v in S16.items() if len(v) == 16}
NON = {'tr': t0['nonce'], 'sess': sess0[16:48], 'zero': bytes(32)}
KEYS = {'priv': priv, 'skey': skey}
H5 = {'op180': struct.pack('<II', 180, 114),
      'op199': struct.pack('<II', 199, 114)}

tried = hits = 0
for (k2, h2), (k3, h3), h6k, (k5, h5), (kk, kb), (nk, n32) in itertools.product(
        S16.items(), MAT.items(), COLL, H5.items(), KEYS.items(), NON.items()):
    h6 = COLL[h6k]
    if len(h6) != 32:
        continue
    pc = SHA(b'D6PATCH\x00' + n32 + SHA(kb) + h2 + h6)
    g = gatelib.gate(h2, h3, h6, cap0, pc)
    key = SHA(b'DIAL6-OUTER\x00' + M_in + h2 + h3 + sha_diag + h6 + g + pc)
    tried += 1
    pt = gcm_decrypt(key, nonce12, ct, tg,
                     b'D6ENV\x00' + cap0 + h5 + sha_diag)
    if pt is not None:
        hits += 1
        print('*** HIT h2=%s h3=%s h6=%s h5=%s k=%s n=%s'
              % (k2, k3, h6k, k5, kk, nk), flush=True)
        print(pt.hex(), flush=True)
        print(pt.decode('utf-8', 'replace'), flush=True)
print('tried=%d hits=%d' % (tried, hits))
