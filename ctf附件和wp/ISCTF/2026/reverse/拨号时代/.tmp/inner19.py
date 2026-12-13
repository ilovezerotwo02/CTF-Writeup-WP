"""内层 D6O1 第三轮：把 pool.snapshot/session.key 拉进候选池。"""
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
trace0 = d[52:52 + tl0]
sess0 = d[52 + tl0:52 + tl0 + sl0]
t0 = parse_trace(trace0)
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
sha_diag = SHA(DIAG)
priv = open('.tmp/priv.der', 'rb').read()
sha_priv = SHA(priv)
M_in = open('.tmp/Minner.bin', 'rb').read()

zf = zipfile.ZipFile(A + r'\assets\pool.snapshot')
sk_hex = zf.read('session.key').strip()
SKEY = bytes.fromhex(sk_hex.decode())          # 32B
relay = zf.read('relay.lua')

hold = []
o = 16
for _ in range(4):
    rnd, stim, port = struct.unpack_from('<III', DIAG, o)
    hold.append((rnd, stim))
    o += 16
PH = b''.join(struct.pack('<II', r, s) for r, s in hold)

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
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
ST20 = struct.pack('<4I', *st)

S16 = {'cap': cap0, 'hint': hint0, 'se0': sess0[0:16], 'zero': bytes(16),
       'tr16': trace0[:16], 'sk0': SKEY[:16], 'sk1': SKEY[16:],
       'd0': sha_diag[:16], 'd1': sha_diag[16:]}
S16 = {k: v for k, v in S16.items() if len(v) == 16}

M32 = {'sk': SKEY, 'Min': M_in, 'hold4': PH, 'POe': PO[-32:], 'trn': t0['nonce'],
       'sha_tr': SHA(trace0), 'se16': sess0[16:48], 'st20': ST20,
       'sha_diag': sha_diag, 'relay': SHA(relay), 'sha_sk': SHA(SKEY),
       'ph_po': PH + PO[:32], 'po_ph': PO[:16] + PH[:16]}
M32 = {k: v for k, v in M32.items() if len(v) == 32}

C32 = dict(M32)
C32['sha_hold'] = SHA(PH)

N32 = {'sk': SKEY, 'trn': t0['nonce'], 'sha_tr': SHA(trace0), 'se16': sess0[16:48],
       'sha_diag': sha_diag, 'hold4': PH, 'zero': bytes(32)}
N32 = {k: v for k, v in N32.items() if len(v) == 32}

P8 = {'180_114': struct.pack('<II', 180, 114),
      '199_114': struct.pack('<II', 199, 114)}

tried = hits = 0
for (sk, s16), (mk, m32), (ck, c32), (k5, h5), (nk, n32) in itertools.product(
        S16.items(), M32.items(), C32.items(), P8.items(), N32.items()):
    pctx = SHA(b'D6PATCH\x00' + n32 + sha_priv + s16 + c32)
    for gk, gf in (('armed', lambda x: bytes(a ^ b for a, b in zip(x, ARMED))),
                   ('raw', lambda x: x)):
        g = gatelib.gate(s16, m32, c32, cap0, gf(pctx))
        key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag + c32 + g + pctx)
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg,
                         b'D6ENV\x00' + cap0 + h5 + sha_diag)
        if pt is not None:
            hits += 1
            print('*** HIT st=%s mat=%s col=%s h5=%s nonce=%s g=%s'
                  % (sk, mk, ck, k5, nk, gk), flush=True)
            print(pt.decode('utf-8', 'replace'), flush=True)
print('tried=%d hits=%d' % (tried, hits))
