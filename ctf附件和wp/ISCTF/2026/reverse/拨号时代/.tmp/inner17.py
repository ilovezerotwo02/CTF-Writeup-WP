"""内层 D6O1 定向：collect = D5HOLD 4 条的 pack('<I4I4') 共 32 字节。"""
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
ARMED = bytes.fromhex(
    '1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
trace0, sess0 = d[52:52 + tl0], d[52 + tl0:52 + tl0 + sl0]
t0 = parse_trace(trace0)
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
sha_diag = SHA(DIAG)
priv = open('.tmp/priv.der', 'rb').read()
sha_priv = SHA(priv)
M_in = open('.tmp/Minner.bin', 'rb').read()

# D5HOLD 4 条
hold = []
o = 16
for i in range(4):
    rnd, stim, port = struct.unpack_from('<III', DIAG, o)
    hold.append((rnd, stim, port))
    o += 16
PH = b''.join(struct.pack('<II', r, s) for r, s, _ in hold)

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
gl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + gl]
ct, tg = body[:-16], body[-16:]

obs = sorted(t0['obs'], key=lambda x: x['rnd'])
PO = b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in obs)
st = list(struct.unpack('<4I', hint0))
STATES = [struct.pack('<4I', *st)]
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
    STATES.append(struct.pack('<4I', *st))

P16 = {'hint': hint0, 'cap': cap0, 'se0': sess0[0:16], 'se16': sess0[16:32],
       'tr32': trace0[32:48], 'zero16': bytes(16), 'mn0': M_in[:16],
       'mo0': bytes.fromhex('df042b862802d45956ac43941f5ed211'[:32]),
       'st0': STATES[0], 'st20': STATES[-1]}
P16 = {k: v for k, v in P16.items() if len(v) == 16}
P32 = {'trn': t0['nonce'], 'sen': sess0[16:48], 'sha_tr': SHA(trace0),
       'Min': M_in, 'sha_diag': sha_diag, 'st20': STATES[-1],
       'PO0': PO[:32], 'POe': PO[-32:], 'sha_PO': SHA(PO)}
P32 = {k: v for k, v in P32.items() if len(v) == 32}
COL = {'hold4': PH, 'sha_hold4': SHA(PH)}
P8 = {'199_114': struct.pack('<II', 199, 114),
      '180_114': struct.pack('<II', 180, 114)}

tried = hits = 0
for (ks, s16), (km, m32), (kc, c32), (kp, cap16), (k5, h5) in itertools.product(
        P16.items(), P32.items(), COL.items(), P16.items(), P8.items()):
    pc = SHA(b'D6PATCH\x00' + t0['nonce'] + sha_priv + s16 + c32)
    for gk, gf in (('armed', lambda x: bytes(a ^ b for a, b in zip(x, ARMED))),
                   ('raw', lambda x: x)):
        g = gatelib.gate(s16, m32, c32, cap16, gf(pc))
        key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag + c32 + g + pc)
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg,
                         b'D6ENV\x00' + cap16 + h5 + sha_diag)
        if pt is not None:
            hits += 1
            print('*** HIT st=%s mat=%s col=%s cap=%s h5=%s g=%s'
                  % (ks, km, kc, kp, k5, gk), flush=True)
            print(pt.decode('utf-8', 'replace'), flush=True)
print('hold4=%s' % PH.hex())
print('tried=%d hits=%d' % (tried, hits))
