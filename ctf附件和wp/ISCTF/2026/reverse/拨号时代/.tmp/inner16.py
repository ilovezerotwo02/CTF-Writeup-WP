"""内层 D6O1：按 relay.lua 的 collect/open 语义做定向爆破。

关键发现（本轮修正）：
- relay.lua 顶层子函数编号 = 0(gsub 助手,内含 1=%02x)、1(排序助手)、2(collect,params=3)、3(open,params=4)。
  `SETFIELD "collect"` 用的 CLOSURE Bx=2 → collect = 那条含 `pack('<I4I4', item.round, item.stimulus)`、
  `assert(#x==135)`、`table.concat` 的函数；proto1 只是排序助手。
- 因此 Host.open 的 6 个 hex 参数语义为：
  hex2=state(16)  hex3=material(32)  hex4=capture(16)  hex5=pack('<II',operation,sequence)(8)
  hex6=collect(32)  hex8=patchCtx(32)=SHA("D6PATCH\0"+nonce32+SHA(privDER)+state16+collect32)
- operation/sequence 实测 = 199 / 114（0xb4 的 x4[32:40] = c7 00 00 00 72 00 00 00，与 CTX5 文本一致）。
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
ARMED = bytes.fromhex(
    '1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
trace0, sess0 = d[52:52 + tl0], d[52 + tl0:52 + tl0 + sl0]
t0 = parse_trace(trace0)
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
sha_diag = SHA(DIAG)
FW = open(A + r'\assets\dsp_handler.bin', 'rb').read()
skey = bytes.fromhex(zipfile.ZipFile(
    A + r'\assets\pool.snapshot').read('session.key').decode().strip())
priv = open('.tmp/priv.der', 'rb').read()
sha_priv = SHA(priv)

env = open('.tmp/contents0.bin', 'rb').read()
rsa_len = struct.unpack_from('<H', env, 4)[0]
p = 6 + rsa_len
nonce12 = env[p:p + 12]
gl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + gl]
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
PO = b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in obs)
PC = b''.join(struct.pack('<IHHIHH', x['rnd'], x['known'], 0, x['port'],
                          x['cap'], x['w']) for x in t0['cals'])

P16 = {
    'cap': cap0, 'hint': hint0, 'se0': sess0[0:16], 'se16': sess0[16:32],
    'tr32': trace0[32:48], 'sk0': skey[:16], 'sk1': skey[16:],
    'st0': STATES[0], 'st20': STATES[-1], 'zero16': bytes(16),
    'mn0': M_in[:16], 'mn1': M_in[16:], 'mo0': M_out[:16], 'mo1': M_out[16:],
}
P32 = {
    'trn': t0['nonce'], 'sen': sess0[16:48], 'sha_tr': SHA(trace0),
    'sha_se': SHA(sess0), 'skey': skey, 'Min': M_in, 'Mout': M_out,
    'sha_diag': sha_diag, 'sha_fw': SHA(FW),
    'sha_states': SHA(b''.join(STATES)), 'sha_PO': SHA(PO), 'sha_PC': SHA(PC),
    'PO0': PO[:32], 'PO_end': PO[-32:],
}
P32 = {k: v for k, v in P32.items() if len(v) == 32}
P16 = {k: v for k, v in P16.items() if len(v) == 16}
P8 = {'199_114': struct.pack('<II', 199, 114),
      '180_114': struct.pack('<II', 180, 114)}
GARG = {'armed': lambda x: bytes(a ^ b for a, b in zip(x, ARMED)),
        'raw': lambda x: x}
PATCH = {
    'nonce_s_key_s_c': lambda s16, c32: SHA(b'D6PATCH\x00' + t0['nonce'] + sha_priv + s16 + c32),
    'nonce_s_c_s': lambda s16, c32: SHA(b'D6PATCH\x00' + sess0[16:48] + sha_priv + s16 + c32),
}

tried = hits = 0
for (ks, s16), (km, m32), (kc, c32), (kp, cap16), (k5, h5), (kg, gf), (kpt, pf) in itertools.product(
        P16.items(), P32.items(), P32.items(), P16.items(), P8.items(),
        GARG.items(), PATCH.items()):
    if len({ks, km, kc, kp}) < 4:
        continue
    pc = pf(s16, c32)
    g = gatelib.gate(s16, m32, c32, cap16, gf(pc))
    key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag + c32 + g + pc)
    tried += 1
    pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + cap16 + h5 + sha_diag)
    if pt is not None:
        hits += 1
        print('*** HIT state=%s mat=%s col=%s cap=%s h5=%s g=%s patch=%s'
              % (ks, km, kc, kp, k5, kg, kpt), flush=True)
        print(pt.decode('utf-8', 'replace'), flush=True)
print('tried=%d hits=%d' % (tried, hits))
