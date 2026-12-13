"""内层 D6O1：hex6(collect32) / hex4(capture16) 全窗口扫描（hex2 固定为 hint0）。"""
import hashlib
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
SHA_PRIV = SHA(PRIV)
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

POOLS = {
    'trace': tr, 'session': se, 'backup': d, 'diag': DIAG, 'fw': FW,
    'blob': BLOB, 'contents': env, 'd6se1': ENVSE1, 'priv': PRIV,
}

OBS = sorted(struct.unpack_from('<IIIHH', tr, 128 + i * 16) for i in range(20))
CAL = sorted(struct.unpack_from('<IIIHH', tr, 320 + i * 16) for i in range(12))
COL0 = SHA(b''.join(struct.pack('<II', o[0], o[1]) for o in OBS))

PACKS = {'199_114': struct.pack('<II', 199, 114),
         '180_114': struct.pack('<II', 180, 114)}


def try_one(s16, m32, col, c16, p8, patchkey=SHA_PRIV, a5mode=0):
    patch = SHA(b'D6PATCH\x00' + NONCE12 + patchkey + s16 + col)
    a5 = bytes(a ^ b for a, b in zip(patch, ARMED)) if a5mode == 0 else patch
    g = gatelib.gate(s16, m32, col, c16, a5)
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)


def report(tag, s16, m32, col, c16, p8, pt):
    print('HIT', tag)
    print('  s16 =', s16.hex())
    print('  m32 =', m32.hex())
    print('  col =', col.hex())
    print('  c16 =', c16.hex())
    print('  p8  =', p8.hex())
    print('  pt  =', pt)
    sys.exit(0)


t0 = time.time()
tried = 0

# 阶段 A：hex6 全 32 字节窗口
print('=== phase A: hex6 = every 32B window ===', flush=True)
for pn, pool in POOLS.items():
    for off in range(0, len(pool) - 31):
        col = pool[off:off + 32]
        for mn, m32 in (('mout', M_OUT), ('min', M_IN)):
            for pkn, p8 in PACKS.items():
                for a5 in (0, 1):
                    tried += 1
                    pt = try_one(hint0, m32, col, cap0, p8, a5mode=a5)
                    if pt:
                        report('A pool=%s off=%d mat=%s pack=%s a5=%d'
                               % (pn, off, mn, pkn, a5), hint0, m32, col, cap0, p8, pt)
    print('  A pool=%s tried=%d %.0fs' % (pn, tried, time.time() - t0), flush=True)

# 阶段 B：hex4 全 16 字节窗口
print('=== phase B: hex4 = every 16B window ===', flush=True)
for pn, pool in POOLS.items():
    for off in range(0, len(pool) - 15):
        c16 = pool[off:off + 16]
        for cn, col in (('sha_obs', COL0), ('n32', N32), ('shatr', SHA_TR)):
            for mn, m32 in (('mout', M_OUT), ('min', M_IN)):
                for pkn, p8 in PACKS.items():
                    for a5 in (0, 1):
                        tried += 1
                        pt = try_one(hint0, m32, col, c16, p8, a5mode=a5)
                        if pt:
                            report('B pool=%s off=%d col=%s mat=%s pack=%s a5=%d'
                                   % (pn, off, cn, mn, pkn, a5),
                                   hint0, m32, col, c16, p8, pt)
    print('  B pool=%s tried=%d %.0fs' % (pn, tried, time.time() - t0), flush=True)

print('tried=%d hits=0 %.0fs' % (tried, time.time() - t0))
