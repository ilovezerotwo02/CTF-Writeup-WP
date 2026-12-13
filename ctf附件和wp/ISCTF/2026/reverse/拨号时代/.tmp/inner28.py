"""内层 D6O1：把「唯一未知」锁定为 collect32，其余按归档语义固定。

归档语义（relay.lua proto3 的实参映射）：
  open_record(key, state, material, capture, pack8, collect32, envelope, patchCtx32)
    key       = RSA 私钥（hex）
    state     = 16B 真实启动态（0x93 链末 = lost_addr 0x20004000 的 16 字节）
    material  = 32B 处理器产物（外层 0xb4 的 x4[0:32]）
    capture   = 16B capture_id
    pack8     = string.pack('<I4I4', operation, sequence)
    collect32 = collect(cal, obs, nonce) → 32B   ← 唯一未知
    envelope  = D6O1 字节（contents0.bin）
    patchCtx  = sha("D6PATCH\\0" + nonce32 + sha(priv) + state16 + collect32)
"""
import hashlib
import itertools
import struct
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
import model93
from aesgcm import gcm_decrypt
from chain_all import parse_trace

A = r'.tmp\apk'
SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
GATE0 = bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
Z32 = b'\x00' * 32

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
trace0 = d[52:52 + tl0]
sess0 = d[52 + tl0:52 + tl0 + sl0]
t = parse_trace(trace0)
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
sha_diag = SHA(DIAG)
sha_priv = SHA(open('.tmp/priv.der', 'rb').read())
M_out = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_in = open('.tmp/Minner.bin', 'rb').read()
NONCE32 = t['nonce']

cal = sorted(t['cals'], key=lambda x: x['rnd'])
obs = sorted(t['obs'], key=lambda x: x['rnd'])
PK = lambda rows, k1='rnd', k2='stim': b''.join(
    struct.pack('<II', r[k1], r[k2]) for r in rows)
PKC = lambda rows: b''.join(
    struct.pack('<II', r['rnd'], r['known']) for r in rows)

st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN16 = struct.pack('<4I', *st)

# ---- collect32 大候选池 ----
C = {}
add = lambda k, v: C.setdefault(k, v) if isinstance(v, bytes) and len(v) == 32 else None
pool = {}
pool['sha_cal'] = SHA(PKC(cal))
pool['sha_obs'] = SHA(PK(obs))
pool['sha_calobs'] = SHA(PKC(cal) + PK(obs))
pool['sha_obscal'] = SHA(PK(obs) + PKC(cal))
pool['sha_obs_n'] = SHA(PK(obs) + NONCE32)
pool['sha_n_obs'] = SHA(NONCE32 + PK(obs))
pool['sha_cal_n'] = SHA(PKC(cal) + NONCE32)
pool['sha_col_all'] = SHA(PKC(cal) + PK(obs) + NONCE32)
pool['sha_chain'] = SHA(CHAIN16)
pool['sha_hint'] = SHA(hint0)
pool['chain2'] = CHAIN16 * 2
pool['hint2'] = hint0 * 2
pool['Mout'] = M_out
pool['Min'] = M_in
pool['sha_Mout'] = SHA(M_out)
pool['sha_Min'] = SHA(M_in)
pool['sha_tr'] = SHA(trace0)
pool['sha_sess'] = SHA(sess0)
pool['sha_priv'] = sha_priv
# 20 条 obs 里任取连续 4 条打包（32B）——collect 可能只取某个 4 元窗
for i in range(len(obs) - 3):
    pool['obs4_%02d' % i] = PK(obs[i:i + 4])
for i in range(len(cal) - 3):
    pool['cal4_%02d' % i] = PKC(cal[i:i + 4])
# 会话载荷里 8 字节对齐的 32 字节窗口
pay = sess0[128:399]
for i in range(0, len(pay) - 31, 1):
    pool['se%03d' % i] = pay[i:i + 32]
# trace 里任意 8 字节对齐窗口
for i in range(0, len(trace0) - 31, 8):
    pool['tr%03d' % i] = trace0[i:i + 32]

C = {k: v for k, v in pool.items() if len(v) == 32}
print('collect 候选 %d 个' % len(C))

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
p = 6 + rl
nonce12 = env[p:p + 12]
gl = struct.unpack_from('<H', env, p + 12)[0]
body = env[p + 14:p + 14 + gl]
ct, tg = body[:-16], body[-16:]

STATE16 = {'chain': CHAIN16, 'hint': hint0}
MAT32 = {'Mout': M_out}
CAP16 = {'cap': cap0}
P8 = {'180_114': struct.pack('<II', 180, 114),
      '199_114': struct.pack('<II', 199, 114)}
N32 = {'trn': NONCE32}

tried = hits = 0
for (ks, s16), (km, m32), (kc, c16), (kl, col32), (kn, n32), (kp, pk8) in \
        itertools.product(STATE16.items(), MAT32.items(), CAP16.items(),
                          C.items(), N32.items(), P8.items()):
    pctx = SHA(b'D6PATCH\x00' + n32 + sha_priv + s16 + col32)
    for gname, g5 in (('armed', bytes(a ^ b for a, b in zip(pctx, GATE0))),
                      ('raw', pctx), ('zero', Z32)):
        g = gatelib.gate(s16, m32, col32, c16, g5)
        key = SHA(b'DIAL6-OUTER\x00' + M_in + s16 + m32 + sha_diag + col32 + g + pctx)
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg, b'D6ENV\x00' + c16 + pk8 + sha_diag)
        if pt is not None:
            hits += 1
            print('*** HIT g5=%s st=%s mat=%s cap=%s col=%s n=%s pack=%s'
                  % (gname, ks, km, kc, kl, kn, kp))
            print(repr(pt))
print('tried=%d hits=%d' % (tried, hits))
