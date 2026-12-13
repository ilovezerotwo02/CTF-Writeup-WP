"""内层 D6O1：绕过 Host.open 六参数，直接用「手头已有材料」派生的 key 打 tag。

37 字节明文 —— 若 Host.open 的 6 个未知参数猜不中，尝试最自然的几种派生。
"""
import hashlib
import struct
import sys
import time

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
from aesgcm import gcm_decrypt

SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
A = r'.tmp\apk'

PRIV = open('.tmp/priv.der', 'rb').read()
d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0 = struct.unpack_from('<I', d, 44)[0]
cap0, hint0 = d[12:28], d[28:44]
tr = d[52:52 + tl0]
se = d[52 + tl0:52 + tl0 + 967]
NONCE32 = tr[32:64]
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()
BLOB = open('.tmp/legacy_blob.bin', 'rb').read()

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
NONCE12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
CT, TG = body[:-16], body[-16:]
RSA_CT = env[6:6 + rl]
print('inner: nonce12=%s ct=%d tag=%s' % (NONCE12.hex(), len(CT), TG.hex()))

# ---- 复算外层 K（已知可解）----
FW = open(A + r'\assets\dsp_handler.bin', 'rb').read()
K_OUT = SHA(b'DIAL4-ENVELOPE\x00' + M_OUT + NONCE32 + SHA(FW) + SHA(tr))

# ---- keytab 8 槽 ----
NAMES = [b'D6-KEYTAB v3', b'session.key[0]', b'session.key[1]', b'nightly:2f9a',
         b'relay.slot', b'envelope.sealed', b'channel.hkdf', b'legacy.mode=off']
SLOTS = {}
pos = 0
for nm in NAMES:
    assert BLOB[pos:pos + len(nm)] == nm, (nm, BLOB[pos:pos + 40])
    SLOTS[nm.decode()] = bytes.fromhex(BLOB[pos + len(nm) + 1:pos + len(nm) + 65].decode())
    pos += len(nm) + 66

KEYS = {
    'M_IN': M_IN,
    'M_OUT': M_OUT,
    'K_OUT': K_OUT,
    'sha_M_IN': SHA(M_IN),
    'sha_M_OUT': SHA(M_OUT),
    'sha(MIN+NONCE12)': SHA(M_IN + NONCE12),
    'sha(NONCE12+MIN)': SHA(NONCE12 + M_IN),
    'sha(D6ENV+MIN)': SHA(b'D6ENV\x00' + M_IN),
    'sha(D6O1+MIN)': SHA(b'D6O1' + M_IN),
    'sha(MIN+DIAG)': SHA(M_IN + DIAG),
    'sha(DIAG+MIN)': SHA(DIAG + M_IN),
    'sha(MIN+RSA)': SHA(M_IN + RSA_CT),
    'sha(RSA+MIN)': SHA(RSA_CT + M_IN),
    'sha(MIN+M_OUT)': SHA(M_IN + M_OUT),
    'sha(M_OUT+MIN)': SHA(M_OUT + M_IN),
    'sha(MIN+NONCE32)': SHA(M_IN + NONCE32),
    'sha(NONCE32+MIN)': SHA(NONCE32 + M_IN),
    'sha(tr)': SHA(tr),
    'sha(se)': SHA(se),
    'sha(DIAG)': SHA(DIAG),
    'sha(tr+se)': SHA(tr + se),
    'sha(se+tr)': SHA(se + tr),
    'nonce32': NONCE32,
    'hint32': hint0 + hint0,
}
for k, v in SLOTS.items():
    KEYS['slot:' + k] = v
    KEYS['sha(slot:' + k + ')'] = SHA(v)
# 两两拼接哈希
sl = list(SLOTS.items())
for i in range(len(sl)):
    for j in range(len(sl)):
        KEYS['slot%s+slot%s' % (i, j)] = SHA(sl[i][1] + sl[j][1])

KEYS = {k: v for k, v in KEYS.items() if len(v) == 32}
print('keys =', len(KEYS))

AADS = {
    'empty': b'',
    'D6ENV': b'D6ENV\x00',
    'D6ENV+cap': b'D6ENV\x00' + cap0,
    'D6ENV+N32': b'D6ENV\x00' + NONCE32,
    'D6ENV+cap+pack+SHA': b'D6ENV\x00' + cap0 + struct.pack('<II', 180, 114) + SHA(DIAG),
    'D6ENV+cap+pack199+SHA': b'D6ENV\x00' + cap0 + struct.pack('<II', 199, 114) + SHA(DIAG),
    'D6ENV+cap+zero8+SHA': b'D6ENV\x00' + cap0 + bytes(8) + SHA(DIAG),
    'D6ENV+MIN+pack+SHA': b'D6ENV\x00' + M_IN + struct.pack('<II', 180, 114) + SHA(DIAG),
    'D6ENV+MOUt+pack+SHA': b'D6ENV\x00' + M_OUT + struct.pack('<II', 180, 114) + SHA(DIAG),
    'D6O1': b'D6O1',
    'D6SEn': b'D6ENV',
    'sha_diag': SHA(DIAG),
    'MIN': M_IN,
    'D6ENV+SHA': b'D6ENV\x00' + SHA(DIAG),
}

if __name__ == '__main__':
    t0 = time.time()
    tried = hits = 0
    for kn, k in KEYS.items():
        for an, aad in AADS.items():
            tried += 1
            pt = gcm_decrypt(k, NONCE12, CT, TG, aad)
            if pt is not None:
                hits += 1
                print('HIT key=%s aad=%s' % (kn, an))
                print('   pt =', pt)
                print('   hex =', pt.hex())
    print('tried=%d hits=%d  %.1fs' % (tried, hits, time.time() - t0))
