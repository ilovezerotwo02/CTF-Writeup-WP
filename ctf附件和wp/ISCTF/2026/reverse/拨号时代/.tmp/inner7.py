"""内层 D6O1 宽域爆破：5 个 hex 参数各自独立取池，AAD 取 3 种变体。"""
import hashlib
import itertools
import struct
import sys
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
import model93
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
LIB = open(A + r'\lib\arm64-v8a\libdial.so', 'rb').read()
sha_diag, sha_tr, sha_dsp, sha_lib = SHA(DIAG), SHA(trace0), SHA(DSP), SHA(LIB)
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

obs = sorted(t0['obs'], key=lambda o: o['rnd'])
st = list(struct.unpack('<4I', hint0))
STATI = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    STATI.append(struct.pack('<4I', *st))

P16 = {'cap': cap0, 'hint': hint0, 'sess16': sess0[16:32],
       'sess0': sess0[0:16], 'zero': bytes(16)}
for i, s in enumerate(STATI):
    P16['st%d' % i] = s
P16 = {k: v for k, v in P16.items() if len(v) == 16}

P32 = {'skey': skey, 'trnonce': t0['nonce'], 'sessnonce': sess0[16:48],
       'sha_tr': sha_tr, 'sha_diag': sha_diag, 'sha_dsp': sha_dsp,
       'sha_lib': sha_lib, 'Mout': M_out, 'Min': M_in,
       'chain_end': STATI[-1], 'sha_states': SHA(b''.join(STATI)),
       'zero': bytes(32)}
P32 = {k: v for k, v in P32.items() if len(v) == 32}

P8 = {'op180': struct.pack('<II', 180, 114),
      'op199': struct.pack('<II', 199, 114),
      'op114_180': struct.pack('<II', 114, 180),
      'txt': b'ord\nart\n', 'zero': bytes(8)}

AADF = {
    'std': lambda h4, h5: b'D6ENV\x00' + h4 + h5 + sha_diag,
    'std0': lambda h4, h5: b'D6ENV\x00' + h4 + h5 + sha_diag + b'\x00',
    'rev': lambda h4, h5: sha_diag + h5 + h4 + b'D6ENV\x00',
}

print('P16=%d P32=%d P8=%d AAD=%d' %
      (len(P16), len(P32), len(P8), len(AADF)), flush=True)

# 先固定 hex2=cap, hex6=trnonce，扫 hex3/hex4/hex8/hex5 × AAD
tried = hits = 0
combos = list(itertools.product(P32, P16, P32, P8))
print('combos=%d' % len(combos), flush=True)
for k3, k4, k8, k5 in combos:
    h2, h3, h4, h6, h8 = cap0, P32[k3], P16[k4], t0['nonce'], P32[k8]
    g = gatelib.gate(h2, h3, h6, h4, h8)
    key = SHA(b'DIAL6-OUTER\x00' + M_in + h2 + h3 + sha_diag + h6 + g + h8)
    for ak, fn in AADF.items():
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg, fn(h4, P8[k5]))
        if pt is not None:
            hits += 1
            print('*** HIT k3=%s k4=%s k8=%s k5=%s aad=%s'
                  % (k3, k4, k8, k5, ak), flush=True)
            print(pt.decode('utf-8', errors='replace'), flush=True)
    if tried % 50000 == 0:
        print('  ...%d' % tried, flush=True)
print('tried=%d hits=%d' % (tried, hits))
