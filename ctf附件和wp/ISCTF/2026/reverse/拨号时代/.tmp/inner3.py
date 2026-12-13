"""按 relay.lua 的 open(key,state,nonce,rec) 字段语义做靶向搜索。

relay.lua proto3 逐字语义（已反编译）：
  open(key, state, nonce, rec):
    A = upval0( collect(key, state, nonce) )         -- 135? 见 proto2 assert #x==135
    M = upval1( string.pack('<I4I4', rec.operation, rec.sequence) )
    P = patch_context(rec.key, rec.state, A, rec.nonce)
    return open_record(rec.key, rec.state, rec.material, rec.capture, M, A,
                       rec.envelope, P)

Host.open 的 6 个 hex 按语义对齐：
  hex2(16) = capture ; hex3(32) = key ; hex4(16) = state
  hex5(8)  = pack(op, seq) ; hex6(32) = nonce ; hex8(32) = material
"""
import hashlib
import struct
import sys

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
skey = bytes.fromhex(
    'bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
ct_len = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + ct_len]
cipher, tag = body[:-16], body[-16:]
M_inner = open('.tmp/Minner.bin', 'rb').read()

obs = sorted(t0['obs'], key=lambda o: o['rnd'])
st = list(struct.unpack('<4I', hint0))
stati = [struct.pack('<4I', *st)]
for o in obs:
    _, st = model93.samp93(o['rnd'], o['stim'], st)
    stati.append(struct.pack('<4I', *st))
chain_end = stati[-1]

pack_stim = b''.join(struct.pack('<II', o['rnd'], o['stim']) for o in obs)
pack_cap = b''.join(struct.pack('<IIIHH', o['rnd'], o['stim'], o['port'],
                               o['cap'], o['w']) for o in obs)
order8 = struct.pack('<II', 180, 114)

# upstream collect() 的候选（relay.lua 断言每项 135 字节）
MATS = {
    'sha_pack_stim': SHA(pack_stim),
    'sha_pack_cap': SHA(pack_cap),
    'sha_chain_end': SHA(chain_end),
    'chain_end': chain_end,
    'sha_all_states': SHA(b''.join(stati)),
    'hint_then_end': hint0 + chain_end[:16],
    'end_then_hint': chain_end[:16] + hint0,
    'sha_diag': sha_diag,
    'sha_dsp': SHA(DSP),
    'sha_tr': SHA(trace0),
    'skey': skey,
    'sessnonce': sess0[16:48],
    'trnonce': t0['nonce'],
}

STATES = {'hint': hint0, 'end': chain_end,
          'sess16': sess0[16:32], 'zero': bytes(16)}
CAPS = {'cap': cap0, 'hintasycap': hint0}
KEYS = {'skey': skey}
NONCES = {'trnonce': t0['nonce'], 'sessnonce': sess0[16:48]}

hits = 0
tried = 0
for sk, state in STATES.items():
    for ck, cap in CAPS.items():
        for kk, key32 in KEYS.items():
            for nk, nonce32 in NONCES.items():
                for mk, mat in MATS.items():
                    if len(mat) != 32:
                        continue
                    h2, h3, h4 = cap, key32, state
                    h5, h6, h8 = order8, nonce32, mat
                    g = gatelib.gate(h2, h3, h6, h4, h8)
                    k = SHA(b'DIAL6-OUTER\x00' + M_inner + h2 + h3 +
                            sha_diag + h6 + g + h8)
                    aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                    tried += 1
                    pt = gcm_decrypt(k, nonce12, cipher, tag, aad)
                    if pt is not None:
                        hits += 1
                        print('*** HIT state=%s cap=%s key=%s nonce=%s mat=%s'
                              % (sk, ck, kk, nk, mk))
                        print(pt.decode('utf-8', errors='replace'))
print('tried=%d hits=%d' % (tried, hits))
