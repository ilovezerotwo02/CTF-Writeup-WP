"""内层 D6O1 终局爆破：relay.lua 语义下的 5 个未知量全组合。

open_record(key, state, material, capture, packResult, collectResult, envelope, patchCtx)
  -> Host.open(priv=key, hex2=state16, hex3=material32, hex4=capture16,
               hex5=packResult8, hex6=collectResult32, hex7=envelope, hex8=patchCtx32)
patchContext(key, state, collect, nonce) = sha("D6PATCH\\0", nonce32, sha(key), state16, collect32)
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
sha_diag = SHA(DIAG)
skey = bytes.fromhex(zipfile.ZipFile(
    A + r'\assets\pool.snapshot').read('session.key').decode().strip())
priv = open('.tmp/priv.der', 'rb').read()

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
cl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + cl]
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

holds = []
for i in range(struct.unpack_from('<I', DIAG, 8)[0]):
    r, sm, po, ca, w = struct.unpack_from('<IIIHH', DIAG, 16 + 16 * i)
    holds.append({'rnd': r, 'stim': sm})
PH = b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in holds)
PO = b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in obs)

# 16B
S16 = {'hint': hint0, 'cap': cap0, 'sess0': sess0[0:16],
       'sess16': sess0[16:32], 'tr32': trace0[32:48],
       'hint_rev': hint0[::-1]}
for i, s in enumerate(STATES):
    S16['st%d' % i] = s
S16 = {k: v for k, v in S16.items() if len(v) == 16}

# 32B
M32 = {'Mout': M_out, 'Min': M_in, 'sha_tr': SHA(trace0),
       'skey': skey, 'sha_chain': SHA(b''.join(STATES)), 'zero': bytes(32)}
M32 = {k: v for k, v in M32.items() if len(v) == 32}

# 32B collect
C32 = {'hold4': PH, 'sha_hold4': SHA(PH), 'obs_head4': PO[:32],
       'sha_obs': SHA(PO), 'sha_obs_be': SHA(
           b''.join(struct.pack('>II', x['rnd'], x['stim']) for x in obs)),
       'sha_chain': SHA(b''.join(STATES))}
C32 = {k: v for k, v in C32.items() if len(v) == 32}

K32 = {'skey': skey, 'priv': priv, 'sha_priv': SHA(priv),
       'sha_skey': SHA(skey)}
N32 = {'tr': t0['nonce'], 'sess': sess0[16:48]}
A16 = {'cap': cap0, 'sess0': sess0[0:16], 'hint': hint0}
H5 = {'op180': struct.pack('<II', 180, 114),
      'op199': struct.pack('<II', 199, 114),
      'op199_0': struct.pack('<II', 199, 0),
      'op180_0': struct.pack('<II', 180, 0)}

AADF = {
    'std': lambda h4, h5: b'D6ENV\x00' + h4 + h5 + sha_diag,
    'envraw': lambda h4, h5: b'D6ENV\x00' + h4 + h5,
}


def hexrun():
    tried = hits = 0
    for (k2, h2), (k3, h3), (k6, h6), (kk, kb), (nk, n32), (k4, h4), (k5, h5) in itertools.product(
            S16.items(), M32.items(), C32.items(), K32.items(), N32.items(),
            A16.items(), H5.items()):
        pc = SHA(b'D6PATCH\x00' + n32 + SHA(kb) + h2 + h6)
        g = gatelib.gate(h2, h3, h6, h4, pc)
        key = SHA(b'DIAL6-OUTER\x00' + M_in + h2 + h3 + sha_diag + h6 + g + pc)
        for ak, fn in AADF.items():
            tried += 1
            pt = gcm_decrypt(key, nonce12, ct, tg, fn(h4, h5))
            if pt is not None:
                hits += 1
                print('*** HIT st=%s mat=%s col=%s k=%s n=%s cap=%s h5=%s aad=%s'
                      % (k2, k3, k6, kk, nk, k4, k5, ak), flush=True)
                print(pt.hex(), flush=True)
                print(pt.decode('utf-8', 'replace'), flush=True)
    return tried, hits


t, h = hexrun()
print('tried=%d hits=%d' % (t, h))
