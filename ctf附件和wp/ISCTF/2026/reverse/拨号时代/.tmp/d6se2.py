"""D6SE1（pool.snapshot/envelope.d6o1，207B）= 题目说的「封存的信封」。
穷举：非对称布局 (nonce12, ct, tag16) 的所有切分 + 一批 key 候选 + AAD 变体。
"""
import hashlib
import struct
import sys
import time
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

from aesgcm import gcm_decrypt

SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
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
SESSKEY = bytes.fromhex('bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')
SHA_TR, SHA_FW, SHA_DIAG = SHA(tr), SHA(FW), SHA(DIAG)
K_OUT = SHA(b'DIAL4-ENVELOPE\x00' + M_OUT + N32 + SHA_FW + SHA_TR)

BLOB = open('.tmp/legacy_blob.bin', 'rb').read()
NAMES = [b'D6-KEYTAB v3', b'session.key[0]', b'session.key[1]', b'nightly:2f9a',
         b'relay.slot', b'envelope.sealed', b'channel.hkdf', b'legacy.mode=off']
KTAB = {}
pos = 0
for nm in NAMES:
    i = BLOB.find(nm, pos)
    KTAB[nm.decode()] = bytes.fromhex(BLOB[i + len(nm) + 1:i + len(nm) + 65].decode())
    pos = i + len(nm) + 66

z = zipfile.ZipFile(A + r'\assets\pool.snapshot')
ENV = z.read('envelope.d6o1')

KEYS = {'kout': K_OUT, 'mout': M_OUT, 'min': M_IN, 'sesskey': SESSKEY,
        'shatr': SHA_TR, 'shadiag': SHA_DIAG, 'n32': N32}
for k, v in KTAB.items():
    KEYS['k_' + k.replace(':', '_').replace('[', '').replace(']', '').replace('=', '_').replace('.', '_')] = v
    KEYS['sh_' + k.replace(':', '_').replace('[', '').replace(']', '').replace('=', '_').replace('.', '_')] = SHA(v)

print('ENV len', len(ENV), 'keys', len(KEYS), flush=True)

# 信封头 18 字节候选（spec 里的「信封头前18字节」）
HDRS = {'env0_18': ENV[:18], 'env4_22': ENV[4:22], 'env5_23': ENV[5:23]}

AADS = []
for hn, h in HDRS.items():
    AADS.append((hn + '+shatr+diag', h + SHA_TR + SHA_DIAG))
    AADS.append((hn + '+diag+shatr', h + SHA_DIAG + SHA_TR))
    AADS.append((hn + '+sha(se)', h + SHA(se)))
    AADS.append((hn, h))
    AADS.append((hn + '+shatr', h + SHA_TR))

t0 = time.time()
tried = 0
for kn, key in KEYS.items():
    if len(key) != 32:
        continue
    for off in range(5, 40):
        for tail in (16, 0):
            # 布局：ENV[:off] 是头，ENV[off:off+12] 是 nonce，其余是 ct+tag
            if off + 12 + 16 > len(ENV):
                continue
            nonce = ENV[off:off + 12]
            rest = ENV[off + 12:]
            ct, tg = rest[:-16], rest[-16:]
            if len(ct) < 8:
                continue
            for an, aad in AADS:
                tried += 1
                pt = gcm_decrypt(key, nonce, ct, tg, aad)
                if pt:
                    print('HIT key=%s off=%d aad=%s' % (kn, off, an))
                    print('  pt =', pt)
                    sys.exit(0)
        # 布局：ENV[off:off+16] 是 tag，之后是 nonce12+ct
        if off + 16 + 12 + 8 <= len(ENV):
            tg = ENV[off:off + 16]
            nonce = ENV[off + 16:off + 28]
            ct = ENV[off + 28:]
            for an, aad in AADS:
                tried += 1
                pt = gcm_decrypt(key, nonce, ct, tg, aad)
                if pt:
                    print('HIT2 key=%s off=%d aad=%s' % (kn, off, an))
                    print('  pt =', pt)
                    sys.exit(0)
    print('  key=%s done tried=%d %.0fs' % (kn, tried, time.time() - t0), flush=True)
print('tried=%d hits=0 %.0fs' % (tried, time.time() - t0))
