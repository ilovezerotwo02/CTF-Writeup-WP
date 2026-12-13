"""内层 D6O1 —— 按 relay.lua 的**正确参数角色**重扫。

patch_context(key, state16, collect32, nonce32)
  = SHA("D6PATCH\\0" + nonce32 + SHA(key) + state16 + collect32)
open_record(key, state16, material32, capture16, pack8, collect32, envelope, patchCtx32)
  -> Host.open(hex2=state16, hex3=material32, hex4=capture16, hex5=pack8,
               hex6=collect32, hex7=envelope, hex8=patchCtx32)
gate = Bridge.gate(state16, material32, collect32, capture16, patchCtx ^ ARMED)
key  = SHA("DIAL6-OUTER\\0" + M_in + state16 + material32 + SHA(diag) + collect32 + gate + patchCtx)
AAD  = "D6ENV\\0" + capture16 + pack8 + SHA(diag)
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
GATE0 = bytes.fromhex(
    '1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
SIG = open(A + r'\assets\classes.sig', 'rb').read()
ARMEDS = {'gate0': GATE0, 'sig': SIG}

NAMES = ['D6-KEYTAB v3', 'session.key[0]', 'session.key[1]', 'nightly:2f9a',
         'relay.slot', 'envelope.sealed', 'channel.hkdf', 'legacy.mode=off']
blob = open('.tmp/legacy_blob.bin', 'rb').read()
KT, pos = {}, 0
for nm in NAMES:
    pos += len(nm)
    KT[nm] = bytes.fromhex(blob[pos + 1:pos + 65].decode())
    pos += 66
MASK16 = bytes.fromhex('b0b406495d7c6d9fba1f3c77591c84cf')
ENVP16 = bytes.fromhex('b62ddbbd4835a2e7bec24ef6bc000b37')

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

# D5HOLD 4 条 -> (round, stimulus) 各 8 字节 = 32 字节 = collect
hold = []
o = 16
for _ in range(4):
    rnd, stim, port = struct.unpack_from('<III', DIAG, o)
    hold.append((rnd, stim))
    o += 16
PH = b''.join(struct.pack('<II', r, s) for r, s in hold)

# OBS 20 条打包（备选 collect）
obs = sorted(t0['obs'], key=lambda x: x['rnd'])
PO = b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in obs)

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
gl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + gl]
ct, tg = body[:-16], body[-16:]

st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
ST20 = struct.pack('<4I', *st)

# ---- 角色化的候选池 ----
STATE16 = {'hint': hint0, 'cap': cap0, 'se0': sess0[0:16], 'zero': bytes(16),
           'mask': MASK16, 'envp': ENVP16, 'sk0': SKEY[:16], 'sk1': SKEY[16:],
           'st0': struct.pack('<4I', *struct.unpack('<4I', hint0)),
           'st20': ST20, 'tr32': trace0[32:48], 'tr0': trace0[:16]}
STATE16 = {k: v for k, v in STATE16.items() if len(v) == 16}

MAT32 = {'Mout': M_out, 'Min': M_in, 'trn': t0['nonce'], 'sha_tr': SHA(trace0),
         'se16': sess0[16:48], 'sk': SKEY, 'sha_diag': sha_diag,
         'po0': PO[:32], 'poe': PO[-32:], 'ph2': PH + PH[:0], 'hold4': PH,
         'mask2': MASK16 * 2, 'envp2': ENVP16 * 2,
         'ph_po': PH + PO[:32]}
for nm, v in KT.items():
    MAT32['kt_' + nm[:8]] = v
MAT32 = {k: v for k, v in MAT32.items() if len(v) == 32}

CAP16 = {'cap': cap0, 'hint': hint0, 'mask': MASK16, 'envp': ENVP16,
         'se0': sess0[0:16], 'zero': bytes(16), 'sk0': SKEY[:16],
         'tr32': trace0[32:48]}
CAP16 = {k: v for k, v in CAP16.items() if len(v) == 16}

# collect 必须是 32 字节 -> 4 条记录
COL32 = {'hold4': PH}
for nm, v in KT.items():
    if len(v) == 32:
        COL32['kt_' + nm[:8]] = v
COL32['sk'] = SKEY
COL32['Mout'] = M_out
COL32['sha_tr'] = SHA(trace0)
COL32['po0'] = PO[:32]
COL32['poe'] = PO[-32:]

NONCE32 = {'trn': t0['nonce'], 'se16': sess0[16:48], 'sha_tr': SHA(trace0),
           'sk': SKEY, 'sha_diag': sha_diag, 'hold4': PH}
NONCE32 = {k: v for k, v in NONCE32.items() if len(v) == 32}

PACK8 = {'180_114': struct.pack('<II', 180, 114),
         '199_114': struct.pack('<II', 199, 114),
         'c7_114': struct.pack('<II', 0xC7, 114)}

tried = hits = 0
for (ks, s16), (km, m32), (kc, cap16), (kl, col32), (kn, n32), (kp, pk8), (gk, ak) in \
        itertools.product(STATE16.items(), MAT32.items(), CAP16.items(),
                          COL32.items(), NONCE32.items(), PACK8.items(),
                          ARMEDS.items()):
    pctx = SHA(b'D6PATCH\x00' + n32 + sha_priv + s16 + col32)
    g = gatelib.gate(s16, m32, col32, cap16,
                     bytes(a ^ b for a, b in zip(pctx, ak)))
    key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag + col32 + g + pctx)
    tried += 1
    pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + cap16 + pk8 + sha_diag)
    if pt is not None:
        hits += 1
        print('*** HIT state=%s mat=%s cap=%s col=%s nonce=%s pack=%s armed=%s'
              % (ks, km, kc, kl, kn, kp, gk), flush=True)
        print(repr(pt), flush=True)
print('tried=%d hits=%d' % (tried, hits))
