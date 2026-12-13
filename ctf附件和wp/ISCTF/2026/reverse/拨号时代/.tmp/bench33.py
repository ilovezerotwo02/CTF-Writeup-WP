"""内层 D6O1：先测速，再决定扫描规模。

K   = sha("DIAL6-OUTER\\0" + M_inner + hex2 + hex3 + sha(diag) + hex6 + gate + hex8)
AAD = "D6ENV\\0" + hex4 + hex5 + sha(diag)
gate = gate(hex2, hex3, hex6, hex4, hex8 ^ ARMED)
hex8 = patchCtx = sha("D6PATCH\\0" + nonce32 + sha(priv) + hex2 + hex6)
"""
import hashlib
import itertools
import struct
import sys
import time

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
from aesgcm import gcm_decrypt
from chain_all import parse_trace
import model93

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

# 0x93 链末状态
obs = sorted(t['obs'], key=lambda x: x['rnd'])
st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN16 = struct.pack('<4I', *st)
print('CHAIN16 =', CHAIN16.hex())


def attempt(s16, m32, col, c16, p8):
    patch = SHA(b'D6PATCH\x00' + NONCE32 + SHA_PRIV + s16 + col)
    a5 = bytes(x ^ y for x, y in zip(patch, ARMED))
    g = gatelib.gate(s16, m32, col, c16, a5)
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)


if __name__ == '__main__':
    P8 = struct.pack('<II', 180, 114)
    t0 = time.time()
    N = 300
    for i in range(N):
        attempt(CHAIN16, M_OUT, bytes(32), cap0, P8)
    dt = time.time() - t0
    print('gate+gcm per call = %.1f us  (%d in %.2fs)' % (dt / N * 1e6, N, dt))
