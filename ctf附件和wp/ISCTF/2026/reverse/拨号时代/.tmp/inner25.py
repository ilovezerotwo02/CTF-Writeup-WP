"""内层 D6O1 定向求解（按字段语义收敛候选）。

角色映射（relay.lua proto3 / Host.open）：
  state16  = trace 的 lost SRAM (lost_bytes=16) -> 由 hint 起跑 20 轮 0x93 链的末态
  material32 = RSA-OAEP 解出的 M_inner
  capture16  = session[80:96] = capture_id
  pack8      = string.pack('<I4I4', operation, sequence)
  collect32  = 4 条 (round, stimulus) 打包
  patchCtx32 = SHA("D6PATCH\\0" + collect32 + SHA(priv) + state16 + nonce32)
  gate       = Bridge.gate(state16, material32, collect32, capture16, patchCtx ^ GATE0)
  key        = SHA("DIAL6-OUTER\\0" + M_inner + state16 + material32 + SHA(diag)
                   + collect32 + gate + patchCtx)
  AAD        = "D6ENV\\0" + capture16 + pack8 + SHA(diag)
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

blob = open('.tmp/legacy_blob.bin', 'rb').read()
NAMES = ['D6-KEYTAB v3', 'session.key[0]', 'session.key[1]', 'nightly:2f9a',
         'relay.slot', 'envelope.sealed', 'channel.hkdf', 'legacy.mode=off']
KT, pos = {}, 0
for nm in NAMES:
    pos += len(nm)
    KT[nm] = bytes.fromhex(blob[pos + 1:pos + 65].decode())
    pos += 66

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
M_out = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
SKEY = bytes.fromhex(zipfile.ZipFile(A + r'\assets\pool.snapshot').read('session.key').strip().decode())

obs = sorted(t0['obs'], key=lambda x: x['rnd'])
PO = b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in obs)

# 0x93 链：hint 起跑，逐轮记状态
st = list(struct.unpack('<4I', hint0))
CHAIN = [bytes(struct.pack('<4I', *st))]
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
    CHAIN.append(bytes(struct.pack('<4I', *st)))
ST_END = CHAIN[-1]
print('chain end (lost SRAM candidate) =', ST_END.hex())

hold = []
o = 16
for _ in range(4):
    r, s_, _p = struct.unpack_from('<III', DIAG, o)
    hold.append((r, s_))
    o += 16
PH = b''.join(struct.pack('<II', r, s_) for r, s_ in hold)

# ---- 候选池（按语义命名）----
STATE16 = {
    'chain_end': ST_END,
    'chain_0': CHAIN[0],
    'chain_10': CHAIN[10],
    'Mout_0': M_out[:16], 'Mout_1': M_out[16:],
    'Min_0': M_in[:16], 'Min_1': M_in[16:],
    'hint': hint0,
    'tr32': trace0[32:48],
}
MAT32 = {'Min': M_in, 'Mout': M_out, 'sha_tr': SHA(trace0), 'skey': SKEY,
         'chain_end_x2': ST_END * 2, 'hold4': PH}
COL32 = {'hold4': PH, 'obs0': PO[:32], 'obs_last': PO[-32:],
         'chain_end_x2': ST_END * 2, 'Min': M_in, 'Mout': M_out, 'skey': SKEY}
for nm, v in KT.items():
    COL32['kt_' + nm[:6]] = v
NONCE32 = {'trn': t0['nonce'], 'se16': sess0[16:48], 'sha_tr': SHA(trace0), 'skey': SKEY}
PACK8 = {'180_114': struct.pack('<II', 180, 114),
         '199_114': struct.pack('<II', 199, 114),
         'c7_114': struct.pack('<II', 0xC7, 114)}
CAP16 = {'cap': cap0, 'hint': hint0}

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
gl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + gl]
ct, tg = body[:-16], body[-16:]
print('inner ct len=%d nonce=%s tag=%s' % (len(ct), nonce12.hex(), tg.hex()))

tried = hits = 0
for (ks, s16), (km, m32), (kc, cap16), (kl, col32), (kn, n32), (kp, pk8) in \
        itertools.product(STATE16.items(), MAT32.items(), CAP16.items(),
                          COL32.items(), NONCE32.items(), PACK8.items()):
    pctx = SHA(b'D6PATCH\x00' + n32 + sha_priv + s16 + col32)
    g = gatelib.gate(s16, m32, col32, cap16, bytes(a ^ b for a, b in zip(pctx, GATE0)))
    key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag + col32 + g + pctx)
    tried += 1
    pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + cap16 + pk8 + sha_diag)
    if pt is not None:
        hits += 1
        print('*** HIT st=%s mat=%s cap=%s col=%s nonce=%s pack=%s'
              % (ks, km, kc, kl, kn, kp))
        print(repr(pt))
print('tried=%d hits=%d' % (tried, hits))
