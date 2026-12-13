"""枚举 material 候选，并把它们加进 inner GCM 的搜索池。"""
import base64
import hashlib
import itertools
import json
import struct
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
import model93
from aesgcm import gcm_decrypt
from chain_all import parse_trace

A = r'.tmp\apk'
SHA = lambda b: hashlib.sha256(b).digest()

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0 = d[12:28]
hint0 = d[28:44]
trace0 = d[52:52 + tl0]
sess0 = d[52 + tl0:52 + tl0 + sl0]
t0 = parse_trace(trace0)

DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
DSP = open(A + r'\assets\dsp_handler.bin', 'rb').read()
LIB = open(A + r'\lib\arm64-v8a\libdial.so', 'rb').read()
sha_diag = SHA(DIAG)
skey = bytes.fromhex(
    'bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
ct_len = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + ct_len]
cipher, tag = body[:-16], body[-16:]
M_inner = open('.tmp/Minner.bin', 'rb').read()
M_outer = bytes.fromhex(
    'df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')

# --- material 候选：都由 20 条 OBS 派生 ---
obs = sorted(t0['obs'], key=lambda o: o['rnd'])
pack_stim = b''.join(struct.pack('<II', o['rnd'], o['stim']) for o in obs)
pack_cap = b''.join(struct.pack('<IIIHH', o['rnd'], o['stim'], o['port'],
                               o['cap'], o['w']) for o in obs)
caps = b''.join(struct.pack('<H', o['cap']) for o in obs)
stims = b''.join(struct.pack('<I', o['stim']) for o in obs)

# 0x93 链末状态
st = list(struct.unpack('<4I', hint0))
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
chain_end = struct.pack('<4I', *st)
# 沿途全部状态拼接
st = list(struct.unpack('<4I', hint0))
stati = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    stati.append(struct.pack('<4I', *st))
all_states = b''.join(stati)

MAT = {
    'pack_stim': SHA(pack_stim), 'pack_cap': SHA(pack_cap),
    'caps': SHA(caps), 'stims': SHA(stims),
    'chain_end': chain_end, 'chain_sha': SHA(chain_end),
    'all_states': SHA(all_states),
    'pack_stim_raw': pack_stim[:32], 'pack_cap_raw': pack_cap[:32],
}
for k, v in MAT.items():
    assert len(v) == 32, (k, len(v))

P16 = {
    'cap': cap0, 'hint': hint0,
    'env_rsa': env[6:22], 'env_tail': env[-16:],
    'sess16': sess0[16:32],
}
P32 = {
    'trnonce': t0['nonce'], 'sessnonce': sess0[16:48],
    'skey': skey, 'sha_tr': SHA(trace0), 'sha_diag': sha_diag,
    'sha_dsp': SHA(DSP), 'sha_lib': SHA(LIB),
    'Mout': M_outer, 'Min': M_inner,
}
P32.update(MAT)
P8 = {
    'op180': struct.pack('<II', 180, 114),
    'op199': struct.pack('<II', 199, 114),
    'op180be': struct.pack('>II', 180, 114),
    'zero': bytes(8),
}

print('P16=%d P32=%d P8=%d' % (len(P16), len(P32), len(P8)))
tried = 0
best = None
for k2, k3, k4, k5, k6, k8 in itertools.product(
        P16, P32, P16, P8, P32, P32):
    h2, h3, h4, h5, h6, h8 = (P16[k2], P32[k3], P16[k4],
                              P8[k5], P32[k6], P32[k8])
    try:
        g = gatelib.gate(h2, h3, h6, h4, h8)
    except AssertionError:
        continue
    key = SHA(b'DIAL6-OUTER\x00' + M_inner + h2 + h3 + sha_diag + h6 + g + h8)
    aad = b'D6ENV\x00' + h4 + h5 + sha_diag
    tried += 1
    pt = gcm_decrypt(key, nonce12, cipher, tag, aad)
    if pt is not None:
        print('*** HIT', k2, k3, k4, k5, k6, k8)
        print(pt.decode('utf-8', errors='replace'))
        break
else:
    print('no hit, tried', tried)
