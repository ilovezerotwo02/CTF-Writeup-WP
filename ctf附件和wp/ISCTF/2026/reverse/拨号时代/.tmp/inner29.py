"""内层 D6O1：把 keytab 巨块当作 hex2..hex8 的来源，配合正确的 patchCtx 顺序做一次
决定性扫描。

keytab 槽（来自 sub_14C6C）：8 个 32B 槽 + session.mask(16B) + envelope.pending(16B)
正好够凑出 Host.open 需要的 16/32/32/16/32/32 六种长度。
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

KT = {
    'keytab3': bytes.fromhex('8b45160c2310431f1b1c3af415c05dcda32bbbe620126f3e03a7ad01c79de88c'),
    'sk0': bytes.fromhex('000ef4f563279fce6d49e4cbe7119ac544ee570443fca5f7243f1e2cdf798ff7'),
    'sk1': bytes.fromhex('8bec112b7066dc34e0134d12184d22c6668bed076352030bb625ee39b3605f7a'),
    'nightly': bytes.fromhex('f0ed30c953477cb960de703728cb07aa657567fd28a59e71bb151002f5107633'),
    'relay.slot': bytes.fromhex('9d62e8f496f3be651f58e452520d6ba7b07d6b365bcba912c536ff695430ed72'),
    'env.sealed': bytes.fromhex('07907506a110ac8b765c03415cd2d031e28bc051fae6ddad0fd0fa8a29cf8014'),
    'chan.hkdf': bytes.fromhex('109b162ea87fdf061b199778daf4c68c0fe8ee305326dce515c8da5cf6dfb528'),
    'legacy.off': bytes.fromhex('dffeeeb2d79c42aa6b919dbaf7e00c7f6f7597d684253e1117f393722a9cfbec'),
}
MASK16 = bytes.fromhex('b0b406495d7c6d9fba1f3c77591c84cf')
ENVP16 = bytes.fromhex('b62ddbbd4835a2e7bec24ef6bc000b37')
SKEY = bytes.fromhex(zipfile.ZipFile(A + r'\assets\pool.snapshot')
                     .read('session.key').strip().decode())
blob = open('.tmp/legacy_blob.bin', 'rb').read()

obs = sorted(t['obs'], key=lambda x: x['rnd'])
st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN16 = struct.pack('<4I', *st)
PK = lambda rows: b''.join(struct.pack('<II', r['rnd'], r['stim']) for r in rows)
COL = {'ge_fit': PK([x for x in obs if x['rnd'] >= t['fit']]),
       'lt_fit': PK([x for x in obs if x['rnd'] < t['fit']][:4])}
COL = {k: v for k, v in COL.items() if len(v) == 32}

P16 = {'mask': MASK16, 'envp': ENVP16, 'cap': cap0, 'tr32': trace0[32:48],
       'chain': CHAIN16, 'hint': hint0, 'Mout0': M_out[:16], 'blob0': blob[:16],
       'blob1': blob[0x41:0x51]}
P32 = dict(KT)
P32.update({'M_in': M_in, 'M_out': M_out, 'skey': SKEY,
            'sha_tr': SHA(trace0), 'sha_diag': sha_diag})
P8 = {'199_114': struct.pack('<II', 199, 114),
      '180_114': struct.pack('<II', 180, 114),
      'zero': b'\x00' * 8}

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
p = 6 + rl
nonce12 = env[p:p + 12]
gl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + gl]
ct, tg = body[:-16], body[-16:]
print('ct=%d tag=%s' % (len(ct), tg.hex()))

tried = hits = 0
best = []
for (ks, s16), (km, m32), (kc, c16), (kl, col32), (kn, n32), (kp, pk8) in \
        itertools.product(P16.items(), P32.items(), P16.items(),
                          COL.items(), P32.items(), P8.items()):
    if len({ks, kc, kn}) < 3:
        continue
    for order in ('CAB', 'ABC'):
        if order == 'CAB':
            pctx = SHA(b'D6PATCH\x00' + col32 + sha_priv + s16 + n32)
        else:
            pctx = SHA(b'D6PATCH\x00' + s16 + n32 + col32)
        for gname, g5 in (('armed', bytes(a ^ b for a, b in zip(pctx, GATE0))),
                          ('raw', pctx), ('zero', Z32)):
            g = gatelib.gate(s16, m32, col32, c16, g5)
            for aadname, aad in (('full', b'D6ENV\x00' + c16 + pk8 + sha_diag),
                                 ('slim', c16 + pk8 + sha_diag),
                                 ('env8', b'D6ENV\x00' + c16 + pk8)):
                key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag
                          + col32 + g + pctx)
                tried += 1
                pt = gcm_decrypt(key, nonce12, ct, tg, aad)
                if pt is not None:
                    hits += 1
                    print('*** HIT order=%s g5=%s aad=%s' % (order, gname, aadname))
                    print('    st=%s mat=%s cap=%s col=%s n=%s pack=%s'
                          % (ks, km, kc, kl, kn, kp))
                    print('   ', repr(pt))
print('tried=%d hits=%d' % (tried, hits))
