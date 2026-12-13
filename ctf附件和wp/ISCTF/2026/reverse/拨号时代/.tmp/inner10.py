"""内层 D6O1：按 relay.lua 语义重建 collect / patchContext 候选，扫 h3/h6/key。"""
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

obs = sorted(t0['obs'], key=lambda o: o['rnd'])
st = list(struct.unpack('<4I', hint0))
STATES = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    STATES.append(struct.pack('<4I', *st))

# collect 候选：pack('<I4I4', round, stimulus) 拼接后取 sha256
raw_rnd = b''.join(struct.pack('<II', o['rnd'], o['stim']) for o in obs)
raw_file = b''.join(struct.pack('<II', o['rnd'], o['stim']) for o in t0['obs'])
raw_cap = b''.join(struct.pack('<II', o['rnd'], o['cap']) for o in obs)

COLLECT = {
    'sha_raw_rnd': SHA(raw_rnd),
    'sha_raw_file': SHA(raw_file),
    'sha_raw_cap': SHA(raw_cap),
    'sha_chain': SHA(b''.join(STATES)),
    'chain_end': STATES[-1],
    'sha_tr': SHA(trace0),
    'zero': bytes(32),
}

MAT = {
    'Min': M_in,
    'trnonce': t0['nonce'],
    'sessnonce': sess0[16:48],
    'skey': skey,
    'sha_tr': SHA(trace0),
    'sha_raw_rnd': SHA(raw_rnd),
    'chain_end': STATES[-1],
}
KEYS = {'skey': skey, 'priv': priv, 'trace': trace0, 'sess': sess0}
NON32 = {'trnonce': t0['nonce'], 'sessnonce': sess0[16:48], 'zero': bytes(32)}

COLLECT = {k: v for k, v in COLLECT.items() if len(v) == 32}
MAT = {k: v for k, v in MAT.items() if len(v) == 32}

h5 = struct.pack('<II', 180, 114)
AADF = {'std': b'D6ENV\x00' + cap0 + h5 + sha_diag}

tried = hits = 0
for (k2, h2), (k4, h4) in [(('hint', hint0), ('cap', cap0))]:
    for k3, h3 in MAT.items():
        for k6, h6 in COLLECT.items():
            for kk, kv in KEYS.items():
                shak = SHA(kv)
                for nk, n32 in NON32.items():
                    pc = SHA(b'D6PATCH\x00' + n32 + shak + h2 + h6)
                    g = gatelib.gate(h2, h3, h6, h4, pc)
                    key = SHA(b'DIAL6-OUTER\x00' + M_in + h2 + h3
                              + sha_diag + h6 + g + pc)
                    for ak, aad in AADF.items():
                        tried += 1
                        pt = gcm_decrypt(key, nonce12, ct, tg, aad)
                        if pt is not None:
                            hits += 1
                            print('*** HIT h3=%s h6=%s key=%s nonce=%s aad=%s'
                                  % (k3, k6, kk, nk, ak), flush=True)
                            print(pt.hex(), pt.decode('utf-8', 'replace'),
                                  flush=True)
print('tried=%d hits=%d' % (tried, hits))
