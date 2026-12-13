"""内层 D6O1：小池语义扫描（含 D5HOLD 4 条作为 collect32 的关键候选）。

hex6 必须 32 字节 => collect 返回 4 条 <I4I4 记录。diagnostic_trace.bin(D5HOLD) 恰好 4 条观测。
"""
import hashlib
import struct
import sys
import time
import zipfile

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
SHA_PRIV = SHA(PRIV)
d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
trace0 = d[52:52 + tl0]
sess0 = d[52 + tl0:52 + tl0 + sl0]
t = parse_trace(trace0)
NONCE32 = t['nonce']
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
SHA_DIAG = SHA(DIAG)
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
NONCE12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
CT, TG = body[:-16], body[-16:]

obs = sorted(t['obs'], key=lambda x: x['rnd'])
cal = sorted(t['cals'], key=lambda x: x['rnd'])
st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN16 = struct.pack('<4I', *st)

hold = parse_hold(A + r'\assets\diagnostic_trace.bin')[3]
print('hold rows =', hold)


def pk(rows, k1, k2):
    return b''.join(struct.pack('<II', r[k1], r[k2]) for r in rows)


COL = {}
try:
    COL['hold_stim'] = pk(hold, 'rnd', 'stim')
    COL['hold_cap'] = pk(hold, 'rnd', 'cap')
except KeyError as e:
    print('hold key missing', e)
COL['obs0_3'] = pk(obs[0:4], 'rnd', 'stim')
COL['obs16_19'] = pk(obs[16:20], 'rnd', 'stim')
COL['obs_last4'] = pk(obs[-4:], 'rnd', 'stim')
COL['cal0_3'] = pk(cal[0:4], 'rnd', 'known')
COL['cal8_11'] = pk(cal[8:12], 'rnd', 'known')
COL['obs_first_stim_round'] = pk(obs[0:4], 'stim', 'rnd')
COL = {k: v for k, v in COL.items() if len(v) == 32}
print('collect32 候选:', list(COL))

S16 = {'hint': hint0, 'chain': CHAIN16, 'cap': cap0, 'Mout0': M_OUT[:16],
       'Min0': M_IN[:16], 'nonce0': NONCE32[:16], 'tr32': trace0[32:48],
       'diag0': DIAG[:16]}
M32 = {'Mout': M_OUT, 'Min': M_IN, 'sha_tr': SHA(trace0), 'sha_diag': SHA_DIAG}
PACK = {'180_114': struct.pack('<II', 180, 114),
        '199_114': struct.pack('<II', 199, 114)}


def attempt(s16, m32, col, c16, p8, a5mode):
    patch = SHA(b'D6PATCH\x00' + NONCE32 + SHA_PRIV + s16 + col)
    if a5mode == 0:
        a5 = bytes(x ^ y for x, y in zip(patch, ARMED))
    elif a5mode == 1:
        a5 = patch
    else:
        a5 = bytes(x ^ y for x, y in zip(patch, col))
    g = gatelib.gate(s16, m32, col, c16, a5)
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)


if __name__ == '__main__':
    t0 = time.time()
    tried = hits = 0
    for sn, s16 in S16.items():
        for mn, m32 in M32.items():
            for cn, col in COL.items():
                for pn, p8 in PACK.items():
                    for a5m in (0, 1, 2):
                        tried += 1
                        pt = attempt(s16, m32, col, cap0, p8, a5m)
                        if pt is not None:
                            hits += 1
                            print('HIT  state=%s mat=%s collect=%s pack=%s a5=%d'
                                  % (sn, mn, cn, pn, a5m))
                            print('     pt.hex =', pt.hex())
                            print('     pt     =', pt)
    print('tried=%d hits=%d  %.1fs' % (tried, hits, time.time() - t0))
