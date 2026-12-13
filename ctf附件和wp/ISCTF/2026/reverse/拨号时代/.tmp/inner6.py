"""用「外层公式 + M_inner」等少量高价值假设直接试内层 D6O1。"""
import hashlib
import itertools
import struct
import sys
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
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
sha_diag, sha_tr, sha_dsp = SHA(DIAG), SHA(trace0), SHA(DSP)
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

Z16, Z32 = bytes(16), bytes(32)
gate_zero = gatelib.gate(Z16, Z32, Z32, Z16, Z32)
print('gate_zero =', gate_zero.hex())

Ms = {'M_in': M_in, 'M_out': M_out, 'M_in0': M_in[:32]}
nonces = {'tr': t0['nonce'], 'se': sess0[16:48]}
fws = {'dsp': sha_dsp, 'diag': sha_diag}
trs = {'sha_tr': sha_tr}

cands = []
# A) 外层公式（DIAL4-ENVELOPE）套 M_inner
for (mk, M), (nk, nn), (fk, f), (tk, tr) in itertools.product(
        Ms.items(), nonces.items(), fws.items(), trs.items()):
    for sep in (b'\x00', b''):
        key = SHA(b'DIAL4-ENVELOPE' + sep + M + nn + f + tr)
        aad_v = [
            ('outer', SHA(sess0[:399]) + tr + (b'ENV4' + nonce12 + b'\x16\x02')),
            ('aad_bs', b'BS2-SEAL\x00' + b''),
        ]
        for ak, aad in aad_v:
            cands.append(('outer/%s/%s/%s/%s/%s' % (mk, nk, fk, tk, ak), key, aad))

# B) Host.open 公式，但 hex2..hex8 全零
key = SHA(b'DIAL6-OUTER\x00' + M_in + Z16 + Z32 + sha_diag + Z32 +
          gate_zero + Z32)
cands.append(('host/zero', key, b'D6ENV\x00' + Z16 + bytes(8) + sha_diag))

# C) gate 本身当 key
cands.append(('gate_zero', gate_zero, b'D6ENV\x00' + Z16 + bytes(8) + sha_diag))

# D) 直接用外层 K
fh = sha_dsp
K_outer = SHA(b'DIAL4-ENVELOPE\x00' + M_out + t0['nonce'] + fh + sha_tr)
cands.append(('K_outer', K_outer, SHA(sess0[:399]) + sha_tr + env[:18]))
cands.append(('K_outer/bs', K_outer, b'D6ENV\x00' + Z16 + bytes(8) + sha_diag))

hits = 0
for name, key, aad in cands:
    pt = gcm_decrypt(key, nonce12, ct, tg, aad)
    if pt is not None:
        hits += 1
        print('*** HIT', name)
        print(pt.decode('utf-8', errors='replace'))
print('tried=%d hits=%d' % (len(cands), hits))
