"""内层 D6O1：AAD 沿用外层结构（信封头前18字节 + trace/session 摘要）的定向扫描。

外层已证：AAD = SHA(session[:endoff]) + SHA(trace) + envelope_head_18。
内层信封头 18 字节 = D6O1(4) + u16le 256 + RSA-ct 前 12 字节。
"""
import hashlib
import struct
import sys
import time

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
from aesgcm import gcm_decrypt
from chain_all import parse_trace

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
SESSKEY = bytes.fromhex('bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')
SHA_TR, SHA_FW, SHA_DIAG = SHA(tr), SHA(FW), SHA(DIAG)
K_OUT = SHA(b'DIAL4-ENVELOPE\x00' + M_OUT + N32 + SHA_FW + SHA_TR)

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
NONCE12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
CT, TG = body[:-16], body[-16:]
HDR18 = env[:18]                     # D6O1 + 0001 + RSA-ct[:12]
HDR_PLAIN18 = env[:6] + bytes(12)    # 只取 magic+len

print('CT=%d TG=%s NONCE12=%s HDR18=%s' % (len(CT), TG.hex(), NONCE12.hex(), HDR18.hex()), flush=True)

# ---- AAD 池：外层结构 + 内层变体 ----
SESS_H = SHA(se[:399])
AADS = {
    'ext_sess+tr+hdr18': SESS_H + SHA_TR + HDR18,
    'ext_sess+tr+hdrplain': SESS_H + SHA_TR + HDR_PLAIN18,
    'ext_full_sess+tr+hdr18': SHA(se) + SHA_TR + HDR18,
    'tr+sess+hdr18': SHA_TR + SESS_H + HDR18,
    'hdr18+sess+tr': HDR18 + SESS_H + SHA_TR,
    'sess+tr+hdr18_raw': se[:399] + tr + HDR18,
    'd6env+sess+tr+hdr18': b'D6ENV\x00' + SESS_H + SHA_TR + HDR18,
    'd6env+c16+p8+diag': b'D6ENV\x00' + cap0 + struct.pack('<II', 180, 114) + SHA_DIAG,
    'd6env+cap+180114+diag': b'D6ENV\x00' + cap0 + struct.pack('<II', 180, 114) + SHA_DIAG,
    'hdr18': HDR18,
    'hdr18+shatr': HDR18 + SHA_TR,
    'sess+tr': SESS_H + SHA_TR,
    'shadiag': SHA_DIAG,
}
AAD_EXTRA = {}
for pn, p8 in (('180_114', struct.pack('<II', 180, 114)),
               ('199_114', struct.pack('<II', 199, 114))):
    for cn, c16 in (('cap', cap0), ('sid', bytes.fromhex('95a6d606576a711b476000b3024488aa'))):
        AAD_EXTRA['d6env_%s_%s' % (cn, pn)] = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
AADS.update(AAD_EXTRA)

# ---- key 池 ----
KEYS = {'min': M_IN, 'mout': M_OUT, 'kout': K_OUT, 'sesskey': SESSKEY,
        'shatr': SHA_TR, 'shadiag': SHA_DIAG, 'shamin': SHA(M_IN),
        'shamout': SHA(M_OUT), 'n32': N32, 'priv_h': SHA(PRIV), 'priv': PRIV[:32]}
KEYS = {k: v for k, v in KEYS.items() if len(v) == 32}

t0 = time.time()
tried = 0
for kn, key in KEYS.items():
    for an, aad in AADS.items():
        tried += 1
        try:
            pt = gcm_decrypt(key, NONCE12, CT, TG, aad)
        except Exception:
            continue
        if pt:
            print('HIT key=%s aad=%s' % (kn, an))
            print('  pt =', pt)
            sys.exit(0)
print('phase1 tried=%d hits=0 %.1fs' % (tried, time.time() - t0), flush=True)

# ---- phase2：tag 位置互换（前 16 字节当 tag） ----
TG2, CT2 = body[:16], body[16:]
print('phase2 TG2=%s CT2=%d' % (TG2.hex(), len(CT2)), flush=True)
for kn, key in KEYS.items():
    for an, aad in AADS.items():
        tried += 1
        try:
            pt = gcm_decrypt(key, NONCE12, CT2, TG2, aad)
        except Exception:
            continue
        if pt:
            print('HIT2 key=%s aad=%s' % (kn, an))
            print('  pt =', pt)
            sys.exit(0)
print('tried=%d hits=0 %.1fs' % (tried, time.time() - t0))
