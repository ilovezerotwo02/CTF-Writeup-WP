"""内层 D6O1：第 5 参（patchCtx）四种喂法 × 精炼候选池。

关键怀疑：解题时 App 并未运行，`Integrity.check` 未执行 → `Bridge.arm` 未调用
→ armed=0 → 第 5 参必须全零（非零则 gate 直接返回 0）。而 Java 侧 hex8 是 patchCtx，
只有在 armed=1 时才 XOR armed key。故必须把「第 5 参喂什么」当成独立维度。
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

fit = t['fit']
obs = sorted(t['obs'], key=lambda x: x['rnd'])
PK = lambda rows: b''.join(struct.pack('<II', r['rnd'], r['stim']) for r in rows)

# collect 候选：四种 4 条组合 + 会话里 8 字节对齐的 32 字节窗口
COL = {
    'ge_fit': PK([x for x in obs if x['rnd'] >= fit]),
    'lt_fit': PK([x for x in obs if x['rnd'] < fit][:4]),
    'first4': PK(obs[:4]),
    'last4': PK(obs[-4:]),
}
hold = []
o = 16
for _ in range(4):
    r, s_, _p = struct.unpack_from('<III', DIAG, o)
    hold.append({'rnd': r, 'stim': s_})
    o += 16
COL['hold4'] = PK(hold)
# 会话载荷里 8 字节对齐的窗口（记录头天然是 8 字节）
pay = sess0[128:399]
for i in range(0, len(pay) - 31):
    COL['s%03d' % i] = pay[i:i + 32]

st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN = struct.pack('<4I', *st)

STATE16 = {'chain': CHAIN, 'hint': hint0, 'cap': cap0,
           'Mout0': M_out[:16], 'tr32': trace0[32:48]}
MAT32 = {'Min': M_in, 'Mout': M_out, 'sha_tr': SHA(trace0),
         'chain2': CHAIN * 2, 'col_ge': COL['ge_fit'], 'col_hold': COL['hold4']}
CAP16 = {'cap': cap0, 'hint': hint0}
P8 = {'199_114': struct.pack('<II', 199, 114),
      '180_114': struct.pack('<II', 180, 114)}
N32 = {'trn': t['nonce'], 'sha_tr': SHA(trace0)}

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
p = 6 + rl
nonce12 = env[p:p + 12]
gl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + gl]
ct, tg = body[:-16], body[-16:]
print('ct=%d tag=%s nonce=%s' % (len(ct), tg.hex(), nonce12.hex()))

tried = hits = 0
for (ks, s16), (km, m32), (kc, c16), (kl, col32), (kn, n32), (kp, pk8) in \
        itertools.product(STATE16.items(), MAT32.items(), CAP16.items(),
                          COL.items(), N32.items(), P8.items()):
    pctx = SHA(b'D6PATCH\x00' + n32 + sha_priv + s16 + col32)
    for gname, g5 in (('armed', bytes(a ^ b for a, b in zip(pctx, GATE0))),
                      ('raw', pctx), ('zero', Z32), ('gate0', GATE0)):
        g = gatelib.gate(s16, m32, col32, c16, g5)
        key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag + col32 + g + pctx)
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + c16 + pk8 + sha_diag)
        if pt is not None:
            hits += 1
            print('*** HIT g5=%s st=%s mat=%s cap=%s col=%s n=%s pack=%s'
                  % (gname, ks, km, kc, kl, kn, kp))
            print(repr(pt))
print('tried=%d hits=%d' % (tried, hits))

# 另一条独立支线：AAD 用 trace nonce / 空；key 里 sha(diag) 换成别的
print('\n--- 变体扫描（固定 st=chain, mat=Min, cap=cap, col=ge_fit, pack=199_114）---')
s16, m32, c16, col32, pk8 = CHAIN, M_in, cap0, COL['ge_fit'], P8['199_114']
ALTS = {'diag': sha_diag, 'trn': t['nonce'], 'sha_pr': sha_priv,
        'sha_env': SHA(env), 'zero': Z32}
tried2 = hits2 = 0
for (an, a1), (bn, b1) in itertools.product(ALTS.items(), ALTS.items()):
    pctx = SHA(b'D6PATCH\x00' + t['nonce'] + sha_priv + s16 + col32)
    for g5 in (bytes(a ^ b for a, b in zip(pctx, GATE0)), pctx, Z32):
        g = gatelib.gate(s16, m32, col32, c16, g5)
        for dom in (b'DIAL6-OUTER\x00', b'DIAL6-OUTER', b'DIAL4-ENVELOPE\x00'):
            key = SHA(dom + M_in + s16 + m32 + a1 + col32 + g + b1)
            for aad in (b'D6ENV\x00' + c16 + pk8 + sha_diag,
                        b'D6ENV\x00' + c16 + pk8 + a1,
                        b'D6ENV\0' + c16 + pk8,
                        c16 + pk8 + sha_diag,
                        b''):
                tried2 += 1
                pt = gcm_decrypt(key, nonce12, ct, tg, aad)
                if pt is not None:
                    hits2 += 1
                    print('*** HIT2 a=%s b=%s dom=%r aad=%r' % (an, bn, dom, aad))
                    print(repr(pt))
print('tried2=%d hits2=%d' % (tried2, hits2))
