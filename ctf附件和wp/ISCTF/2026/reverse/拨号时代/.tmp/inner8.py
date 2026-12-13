"""先不碰 gate：把 key 候选写死，只扫 AAD 的所有结构变体。"""
import hashlib
import itertools
import struct
import sys
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

from aesgcm import gcm_decrypt
from chain_all import parse_trace

A = r'.tmp\apk'
SHA = lambda b: hashlib.sha256(b).digest()

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
trace0, sess0 = d[52:52 + tl0], d[52 + tl0:52 + tl0 + sl0]
t0 = parse_trace(trace0)
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
DSP = open(A + r'\assets\dsp_handler.bin', 'rb').read()
sha_diag, sha_tr = SHA(DIAG), SHA(trace0)
skey = bytes.fromhex(zipfile.ZipFile(
    A + r'\assets\pool.snapshot').read('session.key').decode().strip())

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
ct_len = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + ct_len]
ct, tg = body[:-16], body[-16:]
M_in = open('.tmp/Minner.bin', 'rb').read()
M_out = bytes.fromhex(
    'df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')

KEYS = {
    'M_in': M_in,
    'M_out': M_out,
    'skey': skey,
    'sha_tr': sha_tr,
    'sha_diag': sha_diag,
    'sha_dsp': SHA(DSP),
    'sha_Min': SHA(M_in),
    'sha_Min_tr': SHA(M_in + trace0),
    'trace16': trace0[:32],
}

H4 = {'cap': cap0, 'hint': hint0, 'sess0': sess0[0:16], 'zero': bytes(16)}
H5 = {'op180': struct.pack('<II', 180, 114),
      'op199': struct.pack('<II', 199, 114),
      'zero': bytes(8)}

AADS = {}
for (k4, h4), (k5, h5) in itertools.product(H4.items(), H5.items()):
    AADS['D6ENV/%s/%s' % (k4, k5)] = b'D6ENV\x00' + h4 + h5 + sha_diag
    AADS['D6ENVn/%s/%s' % (k4, k5)] = b'D6ENV' + h4 + h5 + sha_diag
for k4, h4 in H4.items():
    AADS['D6SE1/%s' % k4] = b'D6SE1' + h4 + sha_diag
AADS['bs_seal'] = b'BS2-SEAL\x00'
AADS['seal_env'] = b'BS2-SEAL\x00' + b''.join(
    [SHA(sess0[:399]), sha_tr, env[:18]])

tried = hits = 0
for kk, key in KEYS.items():
    for ak, aad in AADS.items():
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg, aad)
        if pt is not None:
            hits += 1
            print('*** HIT key=%s aad=%s' % (kk, ak))
            print(pt.decode('utf-8', errors='replace'))
print('tried=%d hits=%d' % (tried, hits))
