"""内层 D6O1：把 blob 尾部 session.mask / envelope.pending 的残留材料也纳入。"""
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
GATE0 = bytes.fromhex(
    '1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
SIG = open(A + r'\assets\classes.sig', 'rb').read()
ARMEDS = {'gate0': GATE0, 'sig': SIG}

NAMES = ['D6-KEYTAB v3', 'session.key[0]', 'session.key[1]', 'nightly:2f9a',
         'relay.slot', 'envelope.sealed', 'channel.hkdf', 'legacy.mode=off']
blob = open('.tmp/legacy_blob.bin', 'rb').read()
KT = {}
pos = 0
for nm in NAMES:
    pos += len(nm)
    KT[nm] = bytes.fromhex(blob[pos + 1:pos + 65].decode())
    pos += 66
MASK16 = bytes.fromhex('b0b406495d7c6d9fba1f3c77591c84cf')
ENVP = bytes.fromhex('b62ddbbd4835a2e7bec24ef6bc000b37')

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
trace0 = d[52:52 + tl0]
sess0 = d[52 + tl0:52 + tl0 + sl0]
t0 = parse_trace(trace0)
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
sha_diag = SHA(DIAG)
sha_priv = SHA(open('.tmp/priv.der', 'rb').read())
M_in = open('.tmp/Minner.bin', 'rb').read()
M_out = bytes.fromhex(
    'df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')

zf = zipfile.ZipFile(A + r'\assets\pool.snapshot')
SKEY = bytes.fromhex(zf.read('session.key').strip().decode())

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

H2 = {'hint': hint0, 'cap': cap0, 'se0': sess0[0:16], 'zero': bytes(16),
      'sk0': SKEY[:16], 'sk1': SKEY[16:], 'st20': ST20,
      'mask': MASK16, 'envp': ENVP}
H2 = {k: v for k, v in H2.items() if len(v) == 16}

H3 = {'sk': SKEY, 'Min': M_in, 'Mout': M_out,
      'hold4': PH, 'po0': PO[:32], 'poe': PO[-32:], 'trn': t0['nonce'],
      'sha_tr': SHA(trace0), 'se16': sess0[16:48], 'sha_diag': sha_diag,
      'mask2': MASK16 * 2, 'envp2': ENVP * 2}
for nm, v in KT.items():
    H3['kt' + str(NAMES.index(nm))] = v
H3 = {k: v for k, v in H3.items() if len(v) == 32}

H4 = {'cap': cap0, 'hint': hint0, 'zero': bytes(16), 'se0': sess0[0:16],
      'mask': MASK16, 'envp': ENVP}
H4 = {k: v for k, v in H4.items() if len(v) == 16}

H8N = {'trn': t0['nonce'], 'sk': SKEY, 'sha_tr': SHA(trace0),
       'se16': sess0[16:48], 'sha_diag': sha_diag, 'hold4': PH,
       'mask2': MASK16 * 2}
H8N = {k: v for k, v in H8N.items() if len(v) == 32}

P8 = struct.pack('<II', 180, 114)

tried = hits = 0
for (k2, h2), (k3, h3), (k6, h6), (k4, h4), (k8, h8n), (gk, ak) in itertools.product(
        H2.items(), H3.items(), H3.items(), H4.items(), H8N.items(), ARMEDS.items()):
    pctx = SHA(b'D6PATCH\x00' + h6 + sha_priv + h2 + h8n)
    g = gatelib.gate(h2, h3, h6, h4, bytes(a ^ b for a, b in zip(pctx, ak)))
    key = SHA(b'DIAL6-OUTER\x00' + M_in + h2 + h3 + sha_diag + h6 + g + pctx)
    tried += 1
    pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + h4 + P8 + sha_diag)
    if pt is not None:
        hits += 1
        print('*** HIT h2=%s h3=%s h6=%s h4=%s n=%s armed=%s'
              % (k2, k3, k6, k4, k8, gk), flush=True)
        print(repr(pt), flush=True)
print('tried=%d hits=%d' % (tried, hits))
