"""内层 D6O1：按 trace 的 fit 分界取 collect 的 4 条观测。

collect = 4 条 (round, stimulus) 打包成 32 字节。trace 里 fit=16、nobs=20，
故「拟合分界之后」正好 4 条（round 16..19），这就是 collect 的输入。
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
SKEY = bytes.fromhex(zipfile.ZipFile(A + r'\assets\pool.snapshot').read('session.key').strip().decode())

fit = t['fit']
obs = sorted(t['obs'], key=lambda x: x['rnd'])
print('nobs=%d fit=%d rounds>=fit: %s' % (len(obs), fit,
      [x['rnd'] for x in obs if x['rnd'] >= fit]))

PK = lambda rows: b''.join(struct.pack('<II', r['rnd'], r['stim']) for r in rows)
COL = {
    'ge_fit': PK([x for x in obs if x['rnd'] >= fit]),
    'lt_fit_0': PK([x for x in obs if x['rnd'] < fit][:4]),
    'lt_fit_16': PK([x for x in obs if x['rnd'] < fit][-4:]),
    'first4': PK(obs[:4]),
    'last4': PK(obs[-4:]),
}
# D5HOLD 4 条
hold = []
o = 16
for _ in range(4):
    r, s_, _p = struct.unpack_from('<III', DIAG, o)
    hold.append({'rnd': r, 'stim': s_})
    o += 16
COL['hold4'] = PK(hold)
COL = {k: v for k, v in COL.items() if len(v) == 32}
for k, v in COL.items():
    print('  COL %-10s %s' % (k, v.hex()))

st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN_END = struct.pack('<4I', *st)
print('chain end', CHAIN_END.hex())

STATE16 = {'chain_end': CHAIN_END, 'hint': hint0, 'cap': cap0,
           'Mout0': M_out[:16], 'Min0': M_in[:16], 'tr32': trace0[32:48],
           'sk0': SKEY[:16], 'sk1': SKEY[16:]}
MAT32 = {'Min': M_in, 'Mout': M_out, 'skey': SKEY, 'sha_tr': SHA(trace0),
         'chain2': CHAIN_END * 2}
CAP16 = {'cap': cap0, 'hint': hint0, 'tr32': trace0[32:48]}
N32 = {'trn': t['nonce'], 'se16': sess0[16:48], 'skey': SKEY, 'sha_tr': SHA(trace0)}
P8 = {'180_114': struct.pack('<II', 180, 114),
      '199_114': struct.pack('<II', 199, 114)}

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
p = 6 + rl
nonce12 = env[p:p + 12]
gl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + gl]
ct, tg = body[:-16], body[-16:]

tried = hits = 0
for (ks, s16), (km, m32), (kc, c16), (kl, col32), (kn, n32), (kp, pk8) in \
        itertools.product(STATE16.items(), MAT32.items(), CAP16.items(),
                          COL.items(), N32.items(), P8.items()):
    pctx = SHA(b'D6PATCH\x00' + n32 + sha_priv + s16 + col32)
    g = gatelib.gate(s16, m32, col32, c16,
                     bytes(a ^ b for a, b in zip(pctx, GATE0)))
    key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag + col32 + g + pctx)
    tried += 1
    pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + c16 + pk8 + sha_diag)
    if pt is not None:
        hits += 1
        print('*** HIT st=%s mat=%s cap=%s col=%s nonce=%s pack=%s'
              % (ks, km, kc, kl, kn, kp))
        print(repr(pt))
print('tried=%d hits=%d' % (tried, hits))
