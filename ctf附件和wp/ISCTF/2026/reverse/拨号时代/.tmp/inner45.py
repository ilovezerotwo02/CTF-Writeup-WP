"""内层 D6O1：hex2(state16) 取遍所有附件里每一个 16 字节窗口（步长 1）。"""
import hashlib
import itertools
import struct
import sys
import time
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
from aesgcm import gcm_decrypt

SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
ARMED = bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
A = r'.tmp\apk'

PRIV = open('.tmp/priv.der', 'rb').read()
d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
tr = d[52:52 + tl0]
se = d[52 + tl0:52 + tl0 + sl0]
N32 = tr[32:64]
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
FW = open(A + r'\assets\dsp_handler.bin', 'rb').read()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()
SHA_DIAG = SHA(DIAG)
SHA_TR = SHA(tr)
BLOB = open('.tmp/legacy_blob.bin', 'rb').read()

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
NONCE12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
CT, TG = body[:-16], body[-16:]

z = zipfile.ZipFile(A + r'\assets\pool.snapshot')
ENVSE1 = z.read('envelope.d6o1')

# 所有可扫的字节池
POOLS = {
    'trace': tr, 'session': se, 'backup': d, 'diag': DIAG, 'fw': FW,
    'blob': BLOB, 'contents': env, 'd6se1': ENVSE1, 'priv': PRIV,
}
print({k: len(v) for k, v in POOLS.items()}, flush=True)

MATS = {'mout': M_OUT, 'min': M_IN}
COLS = {'sha_obs': None, 'shatr': SHA_TR, 'n32': N32}
CAL = sorted(struct.unpack_from('<IIIHH', tr, 320 + i * 16) for i in range(12))
OBS = sorted(struct.unpack_from('<IIIHH', tr, 128 + i * 16) for i in range(20))
COLS['sha_obs'] = SHA(b''.join(struct.pack('<II', o[0], o[1]) for o in OBS))
PACKS = {'180_114': struct.pack('<II', 180, 114),
         '199_114': struct.pack('<II', 199, 114)}
CAPS = {'cap': cap0}
SHAK = {'priv': SHA(PRIV)}

t0 = time.time()
tried = 0
for pn, pool in POOLS.items():
    for off in range(0, len(pool) - 15):
        s16 = pool[off:off + 16]
        for mn, m32 in MATS.items():
            for cn, col in COLS.items():
                for xan, c16 in CAPS.items():
                    for pkn, p8 in PACKS.items():
                        tried += 1
                        patch = SHA(b'D6PATCH\x00' + NONCE12 + SHAK['priv'] + s16 + col)
                        a5 = bytes(a ^ b for a, b in zip(patch, ARMED))
                        g = gatelib.gate(s16, m32, col, c16, a5)
                        key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG
                                  + col + g + patch)
                        aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
                        pt = gcm_decrypt(key, NONCE12, CT, TG, aad)
                        if pt:
                            print('HIT pool=%s off=%d mat=%s col=%s cap=%s pack=%s'
                                  % (pn, off, mn, cn, xan, pkn))
                            print('  s16 =', s16.hex())
                            print('  pt  =', pt)
                            sys.exit(0)
    print('  pool=%s done tried=%d %.0fs' % (pn, tried, time.time() - t0), flush=True)
print('tried=%d hits=0 %.0fs' % (tried, time.time() - t0))
