"""内层 D6O1 靶向爆破 v4 —— 收敛候选集，覆盖 relay.lua 的字段语义。

relay.lua proto3: open(key, state, nonce, rec) -> open_record(key, state,
material, capture, envelope, patch_context(...))
Host.open 6 参数语义映射（本脚本按此枚举）：
  hex2 16B capture | hex3 32B key | hex4 16B state | hex5 8B pack(op,seq)
  hex6 32B nonce   | hex8 32B material
"""
import hashlib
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
LIB = open(A + r'\lib\arm64-v8a\libdial.so', 'rb').read()
sha_diag = SHA(DIAG)

z = zipfile.ZipFile(A + r'\assets\pool.snapshot')
skey = bytes.fromhex(z.read('session.key').decode().strip())
envd = z.read('envelope.d6o1')
print('envelope.d6o1 %dB head=%s' % (len(envd), envd[:8].hex()))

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
stati = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    stati.append(struct.pack('<4I', *st))
chain_end = stati[-1]
stims = b''.join(struct.pack('<I', o['stim']) for o in obs)
caps16 = b''.join(struct.pack('<H', o['cap']) for o in obs)

HEX2 = {'cap': cap0, 'hint': hint0, 'sess16': sess0[16:32],
        'envd5': envd[7:23] if len(envd) >= 23 else bytes(16)}
HEX4 = {'hint': hint0, 'cap': cap0, 'sess16': sess0[16:32],
        'envd_lo': envd[5:21] if len(envd) >= 21 else bytes(16),
        'zero': bytes(16)}
HEX3 = {'skey': skey, 'sha_tr': SHA(trace0), 'sha_diag': sha_diag,
        'sha_dsp': SHA(DSP), 'sha_lib': SHA(LIB)}
HEX6 = {'trnonce': t0['nonce'], 'sessnonce': sess0[16:48],
        'sha_tr': SHA(trace0), 'skey': skey, 'sha_diag': sha_diag}
HEX8 = {
    'Mout': M_outer, 'Min': M_inner, 'chain_end': chain_end,
    'sha_chain': SHA(chain_end), 'sha_stim': SHA(stims),
    'sha_caps': SHA(caps16), 'sha_allstates': SHA(b''.join(stati)),
    'sha_diag': sha_diag, 'sha_dsp': SHA(DSP), 'sha_tr': SHA(trace0),
    'skey': skey, 'trnonce': t0['nonce'],
    'envd37_69': envd[37:69] if len(envd) >= 69 else bytes(32),
}
HEX5 = {'op199_114': struct.pack('<II', 199, 114),
        'op180_114': struct.pack('<II', 180, 114)}

tried = hits = 0
for k2, h2 in HEX2.items():
    for k3, h3 in HEX3.items():
        for k4, h4 in HEX4.items():
            for k5, h5 in HEX5.items():
                for k6, h6 in HEX6.items():
                    for k8, h8 in HEX8.items():
                        if len(h8) != 32:
                            continue
                        try:
                            g = gatelib.gate(h2, h3, h6, h4, h8)
                        except AssertionError:
                            continue
                        key = SHA(b'DIAL6-OUTER\x00' + M_inner + h2 + h3 +
                                  sha_diag + h6 + g + h8)
                        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                        tried += 1
                        pt = gcm_decrypt(key, nonce12, cipher, tag, aad)
                        if pt is not None:
                            hits += 1
                            print('*** HIT', k2, k3, k4, k5, k6, k8)
                            print(pt.decode('utf-8', errors='replace'))
print('tried=%d hits=%d' % (tried, hits))
