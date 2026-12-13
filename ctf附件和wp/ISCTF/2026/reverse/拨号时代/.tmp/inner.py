"""内层 D6O1 的 GCM 爆破 —— 在修好 gcm_decrypt 参数顺序之后重跑。

Host.open 布局（Host.java 逐字）：
  hex2 16B, hex3 32B, hex4 16B, hex5 8B, hex6 32B, hex8 32B
  gate  = Bridge.gate(hex2, hex3, hex6, hex4, hex8)
  sha2  = SHA256("DIAL6-OUTER\\0", M, hex2, hex3, sha(diag), hex6, gate, hex8)
  AAD   = "D6ENV\\0" + hex4 + hex5 + sha(diag)
"""
import base64
import hashlib
import itertools
import struct
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
from aesgcm import gcm_decrypt
from chain_all import parse_trace

A = r'.tmp\apk'
SHA = lambda b: hashlib.sha256(b).digest()

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0 = d[12:28]
hint0 = d[28:44]
trace0 = d[52:52 + tl0]
sess0 = d[52 + tl0:52 + tl0 + sl0]
t0 = parse_trace(trace0)

DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
DSP = open(A + r'\assets\dsp_handler.bin', 'rb').read()
LIB = open(A + r'\lib\arm64-v8a\libdial.so', 'rb').read()
sha_diag = SHA(DIAG)
sha_dsp = SHA(DSP)
sha_tr = SHA(trace0)
sess_key = bytes.fromhex(
    'bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')

env = open('.tmp/contents0.bin', 'rb').read()
assert env[:4] == b'D6O1'
rsa_len = struct.unpack_from('<H', env, 4)[0]
rsa_ct = env[6:6 + rsa_len]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
ct_len = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + ct_len]
cipher, tag = body[:-16], body[-16:]
M_inner = open('.tmp/Minner.bin', 'rb').read()
print('env=%dB rsa=%d nonce=%s ctlen=%d M=%s' %
      (len(env), rsa_len, nonce12.hex(), ct_len, M_inner.hex()[:16]))

P16 = {
    'cap': cap0, 'hint': hint0, 'zero': bytes(16),
    'keylo': sess_key[:16], 'keyhi': sess_key[16:],
    'sha_tr_lo': sha_tr[:16], 'sha_diag_lo': sha_diag[:16],
    'nonce_lo': t0['nonce'][:16], 'nonce_hi': t0['nonce'][16:],
}
P32 = {
    'trnonce': t0['nonce'], 'sessnonce': sess0[16:48],
    'sha_tr': sha_tr, 'sha_diag': sha_diag, 'sha_dsp': sha_dsp,
    'sha_lib': SHA(LIB), 'skey': sess_key, 'M': M_inner,
    'zero': bytes(32), 'capcap': cap0 * 2, 'hinthint': hint0 * 2,
}
P8 = {
    'op180': struct.pack('<II', 180, 114),
    'op199': struct.pack('<II', 199, 114),
    'op199b': struct.pack('>II', 199, 114),
    'zero': bytes(8),
}

found = []
n = 0
for k2, k3, k4, k5, k6, k8 in itertools.product(
        P16, P32, P16, P8, P32, P32):
    h2, h3, h4 = P16[k2], P32[k3], P16[k4]
    h5, h6, h8, h7 = P8[k5], P32[k6], P32[k8], env
    try:
        g = gatelib.gate(h2, h3, h6, h4, h8)
    except AssertionError:
        continue
    key = hashlib.sha256(b'DIAL6-OUTER\x00' + M_inner + h2 + h3 +
                         sha_diag + h6 + g + h8).digest()
    aad = b'D6ENV\x00' + h4 + h5 + sha_diag
    n += 1
    pt = gcm_decrypt(key, nonce12, cipher, tag, aad)
    if pt is not None:
        print('*** HIT', k2, k3, k4, k5, k6, k8, pt[:200])
        found.append((k2, k3, k4, k5, k6, k8, pt))
        break
print('tried %d  hits=%d' % (n, len(found)))
for f in found:
    print(f[:6], f[6])
