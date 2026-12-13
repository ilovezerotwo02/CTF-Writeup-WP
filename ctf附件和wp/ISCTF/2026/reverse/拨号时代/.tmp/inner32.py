"""内层 D6O1：hex2 = session_id 的 16 原始字节。

外层 ENV4 解出的 JSON 里 session_id = "95a6d606576a711b476000b3024488aa"
正好 16 个十六进制字符对 → 16 原始字节，恰好等于 Host.open 的 hex2 长度要求。
hex4(16) = capture_id，hex5(8) = pack('<I4I4', 180, 114)。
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
X = lambda a, b: bytes(i ^ j for i, j in zip(a, b))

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

SESSID = bytes.fromhex('95a6d606576a711b476000b3024488aa')   # ← 16B，来自外层 JSON
print('session_id bytes = %s (%d)' % (SESSID.hex(), len(SESSID)))

obs = sorted(t['obs'], key=lambda x: x['rnd'])
st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN16 = struct.pack('<4I', *st)
PK = lambda rows, key: b''.join(struct.pack('<II', r['rnd'], r[key]) for r in rows)
cal = sorted(t['cals'], key=lambda x: x['rnd'])

COL = {
    'ge_fit': PK([x for x in obs if x['rnd'] >= t['fit']], 'stim'),
    'lt_fit': PK([x for x in obs if x['rnd'] < t['fit']][:4], 'stim'),
    'first4': PK(obs[:4], 'stim'),
    'last4': PK(obs[-4:], 'stim'),
    'cal4_0': PK(cal[:4], 'known'),
    'hold4': b''.join(struct.pack('<II', r, s)
                      for r, s in [(20, 0x394c6b1a), (21, 0x62626398),
                                   (22, 0x399a70c0), (23, 0x59078f99)]),
    'Mout': M_out, 'Min': M_in,
    'sha_tr': SHA(trace0),
    'sha_obs': SHA(PK(obs, 'stim')),
    'sha_all': SHA(PK(cal, 'known') + PK(obs, 'stim')),
    'chain2': CHAIN16 * 2,
    'sessid2': SESSID * 2,
}
COL = {k: v for k, v in COL.items() if len(v) == 32}

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
nonce12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
ct, tg = body[:-16], body[-16:]

# hex2 候选：session_id（首选）、其余 16B 材料
H2 = {'sessid': SESSID, 'chain': CHAIN16, 'hint': hint0,
      'Mout0': M_out[:16], 'Min0': M_in[:16], 'tr32': trace0[32:48]}
# hex3 / hex6 / hex8：32B
H3 = {'Mout': M_out, 'Min': M_in, 'sha_tr': SHA(trace0), 'sha_diag': sha_diag,
      'sha_priv': sha_priv, 'sessid2': SESSID * 2}
# hex4(16) / hex5(8)
H4 = {'cap': cap0, 'sessid': SESSID, 'hint': hint0}
H5 = {'199_114': struct.pack('<II', 199, 114),
      '180_114': struct.pack('<II', 180, 114)}

tried = hits = 0
for (k2, h2), (k3, h3), (k6, h6), (k8, h8), (k4, h4), (k5, h5) in itertools.product(
        H2.items(), H3.items(), H3.items(), H3.items(), H4.items(), H5.items()):
    for gname, g5 in (('armed', X(h8, GATE0)), ('raw', h8), ('zero', Z32)):
        g = gatelib.gate(h2, h3, h6, h4, g5)
        key = SHA(b'DIAL6-OUTER\x00' + M_in + h2 + h3 + sha_diag + h6 + g + h8)
        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg, aad)
        if pt is not None:
            hits += 1
            print('*** HIT h2=%s h3=%s h6=%s h8=%s h4=%s h5=%s g5=%s'
                  % (k2, k3, k6, k8, k4, k5, gname))
            print(repr(pt))
            sys.stdout.flush()
print('tried=%d hits=%d' % (tried, hits))
