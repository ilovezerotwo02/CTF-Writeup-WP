"""按 relay.lua<->Host.open 参数映射爆破内层 D6O1。

relay.lua proto3 open(key,state,nonce,rec):
  collectResult = collect(key,state,nonce)
  packResult    = string.pack('<I4I4', rec.operation, rec.sequence)     # 8B
  patchCtx      = patch_context(rec.key, rec.state, collectResult, rec.nonce)  # 32B -> hex
  open_record(key, state, material, capture, packResult, collectResult, envelope, patchCtx)
Java Host.open(str..str8) = (priv, hex2,hex3,hex4,hex5,hex6,hex7,hex8)
 => hex2=state(16) hex3=material(32) hex4=capture(16) hex5=packResult(8)
    hex6=collectResult(32) hex7=envelope  hex8=patchCtx(32)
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
SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()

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
priv = open('.tmp/priv.der', 'rb').read()
sha_priv = SHA(priv)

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
STATES = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    STATES.append(struct.pack('<4I', *st))

# ---- 16 字节候选 ----
P16 = {'cap': cap0, 'hint': hint0, 'sess16': sess0[16:32],
       'sess0': sess0[0:16], 'tr16': trace0[32:48]}
for i, s in enumerate(STATES):
    P16['st%d' % i] = s
P16 = {k: v for k, v in P16.items() if len(v) == 16}

# ---- 32 字节候选 ----
P32 = {'Mout': M_out, 'Min': M_in, 'trnonce': t0['nonce'],
       'sessnonce': sess0[16:48], 'skey': skey, 'sha_tr': sha_tr,
       'sha_diag': sha_diag, 'chain_end': STATES[-1],
       'sha_chain': SHA(b''.join(STATES)), 'sha_sess': SHA(sess0),
       'zero': bytes(32)}
P32 = {k: v for k, v in P32.items() if len(v) == 32}

# ---- 8 字节候选 ----
P8 = {'op180': struct.pack('<II', 180, 114),
      'op199': struct.pack('<II', 199, 114),
      'oprev': struct.pack('<II', 114, 180),
      'opc7_114': struct.pack('<II', 0xC7, 114),
      'zero': bytes(8)}

AADF = {
    'std': lambda h4, h5: b'D6ENV\x00' + h4 + h5 + sha_diag,
    'std_nodiag': lambda h4, h5: b'D6ENV\x00' + h4 + h5,
}

print('P16=%d P32=%d P8=%d' % (len(P16), len(P32), len(P8)), flush=True)

tried = hits = 0
combos = list(itertools.product(P16, P32, P16, P32, P8))
print('combos=%d' % len(combos), flush=True)

for k2, k3, k4, k6, k5 in combos:
    h2, h3, h4, h6 = P16[k2], P32[k3], P16[k4], P32[k6]
    h5 = P8[k5]
    # patchContext(key, state=h2, collect=h6, nonce) -> hex8
    for nk, nn in (('trnonce', t0['nonce']), ('zero', bytes(32))):
        pc = SHA(b'D6PATCH\x00' + nn + sha_priv + h2 + h6)
        g = gatelib.gate(h2, h3, h6, h4, pc)
        key = SHA(b'DIAL6-OUTER\x00' + M_in + h2 + h3 + sha_diag + h6 + g + pc)
        for ak, fn in AADF.items():
            tried += 1
            pt = gcm_decrypt(key, nonce12, ct, tg, fn(h4, h5))
            if pt is not None:
                hits += 1
                print('*** HIT %s/%s/%s/%s/%s aad=%s nonce=%s' %
                      (k2, k3, k4, k6, k5, ak, nk), flush=True)
                print(pt.decode('utf-8', errors='replace'), flush=True)
    if tried % 40000 == 0:
        print('  ...%d hits=%d' % (tried, hits), flush=True)
print('tried=%d hits=%d' % (tried, hits))
