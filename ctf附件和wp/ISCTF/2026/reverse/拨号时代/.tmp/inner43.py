"""内层 D6O1：加入 rec.nonce（patch 前导 32B）这一维 —— 此前一直固定用 trace nonce。"""
import hashlib
import struct
import sys
import time

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
import model93
from aesgcm import gcm_decrypt
from chain_all import parse_trace
from segchain import parse_hold

SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
ARMED = bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
A = r'.tmp\apk'

PRIV = open('.tmp/priv.der', 'rb').read()
d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
tr = d[52:52 + tl0]
se = d[52 + tl0:52 + tl0 + sl0]
t = parse_trace(tr)
N32 = t['nonce']
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
FW = open(A + r'\assets\dsp_handler.bin', 'rb').read()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()
SID = bytes.fromhex('95a6d606576a711b476000b3024488aa')
SESSKEY = bytes.fromhex('bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')
MASK16 = bytes.fromhex('b0b406495d7c6d9fba1f3c77591c84cf')
ENVP16 = bytes.fromhex('b62ddbbd4835a2e7bec24ef6bc000b37')
SHA_TR, SHA_FW, SHA_DIAG = SHA(tr), SHA(FW), SHA(DIAG)

BLOB = open('.tmp/legacy_blob.bin', 'rb').read()
NAMES = [b'D6-KEYTAB v3', b'session.key[0]', b'session.key[1]', b'nightly:2f9a',
         b'relay.slot', b'envelope.sealed', b'channel.hkdf', b'legacy.mode=off']
KTAB = {}
pos = 0
for nm in NAMES:
    i = BLOB.find(nm, pos)
    KTAB[nm.decode()] = bytes.fromhex(BLOB[i + len(nm) + 1:i + len(nm) + 65].decode())
    pos = i + len(nm) + 66

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
NONCE12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
CT, TG = body[:-16], body[-16:]

obs = sorted(t['obs'], key=lambda x: x['rnd'])
cal = sorted(t['cals'], key=lambda x: x['rnd'])
hold = parse_hold(A + r'\assets\diagnostic_trace.bin')[3]


def chain(seed, rows):
    st = list(struct.unpack('<4I', seed))
    for x in rows:
        _, st = model93.samp93(x['rnd'], x['stim'], st)
    return struct.pack('<4I', *st)


CH20 = chain(hint0, obs)
CH24 = chain(CH20, hold)
def pk(rows, k1, k2):
    return b''.join(struct.pack('<II', r[k1], r[k2]) for r in rows)


# rec.nonce 候选（32B，patch_context 的首字段）
PLEAD = {'n32': N32, 'shatr': SHA_TR, 'sesskey': SESSKEY, 'shadiag': SHA_DIAG,
         'mout': M_OUT, 'min': M_IN, 'k_sealed': KTAB['envelope.sealed'],
         'k_sk0': KTAB['session.key[0]']}

COL = {'hold_rs': pk(hold, 'rnd', 'stim'),
       'obs0_4_rs': pk(obs[0:4], 'rnd', 'stim'),
       'obs16_20_rs': pk(obs[16:20], 'rnd', 'stim'),
       'cal0_4_rk': pk(cal[0:4], 'rnd', 'known'),
       'shatr': SHA_TR, 'shadiag': SHA_DIAG,
       'sesskey': SESSKEY, 'n32': N32, 'mout': M_OUT, 'min': M_IN}
COL = {k: v for k, v in COL.items() if len(v) == 32}

MAT = {'mout': M_OUT, 'min': M_IN, 'shatr': SHA_TR, 'sesskey': SESSKEY}

S16 = {'hint': hint0, 'cap': cap0, 'sid': SID, 'mask': MASK16, 'envp': ENVP16,
       'ch20lo': CH20[:16], 'ch20hi': CH20[16:], 'ch24lo': CH24[:16],
       'moutlo': M_OUT[:16], 'n32lo': N32[:16], 'sklo': SESSKEY[:16]}
S16 = {k: v for k, v in S16.items() if len(v) == 16}

SHAKEY = {'priv': SHA(PRIV), 'sesskey': SHA(SESSKEY)}
PACKS = {'180_114': struct.pack('<II', 180, 114),
         '199_114': struct.pack('<II', 199, 114)}


def run(pl, shak, s16, m32, col, c16, p8):
    patch = SHA(b'D6PATCH\x00' + pl + shak + s16 + col)
    g = gatelib.gate(s16, m32, col, c16, bytes(a ^ b for a, b in zip(patch, ARMED)))
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)


t0 = time.time()
tried = 0
total = len(PLEAD) * len(SHAKEY) * len(S16) * len(MAT) * len(COL) * len(S16) * len(PACKS)
print('PLEAD=%d COL=%d S16=%d MAT=%d => %d' % (len(PLEAD), len(COL), len(S16), len(MAT), total), flush=True)
for ln, pl in PLEAD.items():
    for kn, shak in SHAKEY.items():
        for sn, s16 in S16.items():
            for mn, m32 in MAT.items():
                for cn, col in COL.items():
                    for xn, c16 in S16.items():
                        for pn, p8 in PACKS.items():
                            tried += 1
                            pt = run(pl, shak, s16, m32, col, c16, p8)
                            if pt:
                                print('HIT lead=%s key=%s state=%s mat=%s col=%s cap=%s pack=%s'
                                      % (ln, kn, sn, mn, cn, xn, pn))
                                print('  pt =', pt)
                                sys.exit(0)
    print('  lead=%s done tried=%d %.0fs' % (ln, tried, time.time() - t0), flush=True)
print('tried=%d hits=0 %.0fs' % (tried, time.time() - t0))
