"""内层 D6O1：把「gate 的实参」与「key 公式里的 hex8」解耦。

armed 时 `Bridge.gate` 内部把第 5 参 XOR armed key 后再进 shellcode；而
`Host.open` 的 key 公式里用的是**原始 hex8 变量**。这两者在解题时可以有
不同的取值（自洽解 = hex8 = patchCtx，gate 实参 = patchCtx ^ gate0；但也
存在 hex8 = patchCtx ^ gate0、gate 实参 = patchCtx 的写法）。故两者独立枚举。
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

obs = sorted(t['obs'], key=lambda x: x['rnd'])
st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN16 = struct.pack('<4I', *st)
PK = lambda rows, key: b''.join(struct.pack('<II', r['rnd'], r[key]) for r in rows)
cal = sorted(t['cals'], key=lambda x: x['rnd'])

COL = {}
COL['ge_fit'] = PK([x for x in obs if x['rnd'] >= t['fit']], 'stim')
COL['lt_fit'] = PK([x for x in obs if x['rnd'] < t['fit']][:4], 'stim')
COL['first4'] = PK(obs[:4], 'stim')
COL['last4'] = PK(obs[-4:], 'stim')
COL['cal4_0'] = PK(cal[:4], 'known')
COL['cal4_8'] = PK(cal[8:12], 'known')
COL['hold4'] = b''.join(struct.pack('<II', r, s)
                        for r, s in [(20, 0x394c6b1a), (21, 0x62626398),
                                     (22, 0x399a70c0), (23, 0x59078f99)])
COL['Mout'] = M_out
COL['Min'] = M_in
COL['sha_tr'] = SHA(trace0)
COL['sha_obs'] = SHA(PK(obs, 'stim'))
COL['sha_col'] = SHA(PK(cal, 'known') + PK(obs, 'stim'))
COL['chain2'] = CHAIN16 * 2
COL = {k: v for k, v in COL.items() if len(v) == 32}

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
nonce12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
ct, tg = body[:-16], body[-16:]

P16 = {'chain': CHAIN16, 'hint': hint0, 'cap': cap0, 'tr32': trace0[32:48]}
MAT = {'Mout': M_out, 'Min': M_in}
PACK = {'199_114': struct.pack('<II', 199, 114),
        '180_114': struct.pack('<II', 180, 114)}
NON = {'trn': t['nonce'], 'sha_tr': SHA(trace0)}

tried = hits = 0
for (ks, s16), (km, m32), (kp, pk8), (kn, n32), (kl, col32) in \
        itertools.product(P16.items(), MAT.items(), PACK.items(),
                          NON.items(), COL.items()):
    for porder in ('CAB', 'ABC'):
        pctx = (SHA(b'D6PATCH\x00' + n32 + sha_priv + s16 + col32) if porder == 'CAB'
                else SHA(b'D6PATCH\x00' + s16 + col32 + n32))
        for gname, g5 in (('armed', X(pctx, GATE0)), ('raw', pctx), ('zero', Z32)):
            g = gatelib.gate(s16, m32, col32, cap0, g5)
            for hname, h8 in (('pctx', pctx), ('pctx^g0', X(pctx, GATE0)), ('zero', Z32)):
                key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag
                          + col32 + g + h8)
                aad = b'D6ENV\x00' + cap0 + pk8 + sha_diag
                tried += 1
                pt = gcm_decrypt(key, nonce12, ct, tg, aad)
                if pt is not None:
                    hits += 1
                    print('*** HIT po=%s g5=%s h8=%s st=%s mat=%s col=%s pack=%s n=%s'
                          % (porder, gname, hname, ks, km, kl, kp, kn))
                    print(repr(pt))
                    sys.stdout.flush()
print('tried=%d hits=%d' % (tried, hits))
