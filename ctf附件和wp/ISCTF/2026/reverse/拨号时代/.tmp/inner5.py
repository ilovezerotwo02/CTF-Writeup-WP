"""内层 D6O1 宽域扫描：把 state(16B)/material(32B) 的候选扩展到
session/trace 的所有对齐切片、0x93 链沿途状态、以及 0xb4 的输出片段。
"""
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
cap0 = d[12:28]
hint0 = d[28:44]
trace0 = d[52:52 + tl0]
sess0 = d[52 + tl0:52 + tl0 + sl0]
t0 = parse_trace(trace0)

DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
DSP = open(A + r'\assets\dsp_handler.bin', 'rb').read()
sha_diag = SHA(DIAG)
z = zipfile.ZipFile(A + r'\assets\pool.snapshot')
skey = bytes.fromhex(z.read('session.key').decode().strip())

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
ct_len = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + ct_len]
cipher, tag = body[:-16], body[-16:]
M_inner = open('.tmp/Minner.bin', 'rb').read()
M_outer = bytes.fromhex(
    'df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')

obs = sorted(t0['obs'], key=lambda o: o['rnd'])
st = list(struct.unpack('<4I', hint0))
STATI = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    STATI.append(struct.pack('<4I', *st))

# 16B 候选
H16 = {'cap': cap0, 'hint': hint0}
for i, s in enumerate(STATI):
    H16['st%d' % i] = s
for i in range(0, len(sess0) - 15, 16):
    H16['se%03x' % i] = sess0[i:i + 16]
for i in range(0, len(trace0) - 15, 16):
    H16['tr%03x' % i] = trace0[i:i + 16]
H16['m16'] = M_outer[:16]
H16['min16'] = M_inner[:16]

# 32B 候选
H32 = {'Mout': M_outer, 'Min': M_inner, 'skey': skey,
       'trnonce': t0['nonce'], 'sessnonce': sess0[16:48],
       'sha_tr': SHA(trace0), 'sha_diag': sha_diag, 'sha_dsp': SHA(DSP)}
for i, s in enumerate(STATI):
    H32['sha_st%d' % i] = SHA(s)
H32['chain_end'] = STATI[-1]
H32['sha_states'] = SHA(b''.join(STATI))
for i in range(0, len(sess0) - 31, 32):
    H32['se%03x' % i] = sess0[i:i + 32]
for i in range(0, len(trace0) - 31, 32):
    H32['tr%03x' % i] = trace0[i:i + 32]

H5 = {'op199': struct.pack('<II', 199, 114),
      'op180': struct.pack('<II', 180, 114),
      'txt': b'ord\nart\n',
      'zero': bytes(8)}

H16 = {k: v for k, v in H16.items() if len(v) == 16}
H32 = {k: v for k, v in H32.items() if len(v) == 32}

print('H16=%d H32=%d H5=%d' % (len(H16), len(H32), len(H5)), flush=True)

FIX2 = {'cap': cap0}
FIX3 = {'skey': skey, 'sha_tr': SHA(trace0)}
FIX6 = {'trnonce': t0['nonce'], 'sessnonce': sess0[16:48]}

tried = hits = 0
for k2, h2 in FIX2.items():
    for k3, h3 in FIX3.items():
        for k6, h6 in FIX6.items():
            for k4, h4 in H16.items():
                for k8, h8 in H32.items():
                    for k5, h5 in H5.items():
                        g = gatelib.gate(h2, h3, h6, h4, h8)
                        key = SHA(b'DIAL6-OUTER\x00' + M_inner + h2 + h3 +
                                  sha_diag + h6 + g + h8)
                        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                        tried += 1
                        if tried % 20000 == 0:
                            print('  ...%d' % tried, flush=True)
                        pt = gcm_decrypt(key, nonce12, cipher, tag, aad)
                        if pt is not None:
                            hits += 1
                            print('*** HIT', k2, k3, k4, k5, k6, k8, flush=True)
                            print(pt.decode('utf-8', errors='replace'), flush=True)
print('tried=%d hits=%d' % (tried, hits))
