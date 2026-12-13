"""内层 D6O1：用 libdial.so keytab（D6-KEYTAB v3）的 8 个命名槽做候选。"""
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
SKEY = bytes.fromhex(zf.read('session.key').strip().decode())
relay = zf.read('relay.lua')

# keytab（legacyblob.py 重建出的 8 槽）
KEYTAB = {
    'kt_sess0': 'c000ef4f563279fce6d49e4cbe7119ac544ee570443fca5f7243f1e2cdf798f',
    'kt_sess1': 'f78bec112b7066dc34e0134d12184d22c6668bed076352030bb625ee39b3605',
    'kt_night': 'f7af0ed30c953477cb960de703728cb07aa657567fd28a59e71bb151002f510',
    'kt_relay': '76339d62e8f496f3be651f58e452520d6ba7b07d6b365bcba912c536ff69543',
    'kt_env': '0ed7207907506a110ac8b765c03415cd2d031e28bc051fae6ddad0fd0fa8a29',
    'kt_hkdf': 'cf8014109b162ea87fdf061b199778daf4c68c0fe8ee305326dce515c8da5cf',
    'kt_legacy': '6dfb528dffeeeb2d79c42aa6b919dbaf7e00c7f6f7597d684253e1117f39372',
    'kt_tab': '8b45160c2310431f1b1c3af415c05dcda32bbbe620126f3e03a7ad01c79de88',
}
KT = {k: bytes.fromhex(v) for k, v in KEYTAB.items()}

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
       'tr16': trace0[:16], 'sk0': SKEY[:16], 'sk1': SKEY[16:]}
for k, v in KT.items():
    S16[k + '_a'] = v[:16]
    S16[k + '_b'] = v[16:]

C32 = {'sk': SKEY, 'Min': M_in, 'hold4': PH, 'POe': PO[-32:], 'trn': t0['nonce'],
       'sha_tr': SHA(trace0), 'se16': sess0[16:48], 'st20': ST20,
       'sha_diag': sha_diag, 'relay': SHA(relay), 'shaPH': SHA(PH)}
C32.update(KT)

M32 = dict(C32)

N32 = {'trn': t0['nonce'], 'sha_tr': SHA(trace0), 'se16': sess0[16:48],
       'sk': SKEY, 'sha_diag': sha_diag, 'hold4': PH}
N32.update(KT)

P8 = {'180_114': struct.pack('<II', 180, 114),
      '199_114': struct.pack('<II', 199, 114)}

tried = hits = 0
for (mk, m32), (ck, c32), (nk, n32) in itertools.product(
        M32.items(), C32.items(), N32.items()):
    pctx = SHA(b'D6PATCH\x00' + n32 + sha_priv + cap0 + c32)
    for gk, gf in (('armed', lambda x: bytes(a ^ b for a, b in zip(x, ARMED))),
                   ('raw', lambda x: x)):
        g = gatelib.gate(cap0, m32, c32, hint0, gf(pctx))
        key = SHA(b'DIAL6-OUTER\x00' + M_in + cap0 + m32 + sha_diag + c32 + g + pctx)
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg,
                         b'D6ENV\x00' + hint0 + P8['180_114'] + sha_diag)
        if pt is not None:
            hits += 1
            print('*** HIT mat=%s col=%s nonce=%s g=%s' % (mk, ck, nk, gk), flush=True)
            print(pt.decode('utf-8', 'replace'), flush=True)
print('tried=%d hits=%d' % (tried, hits))
