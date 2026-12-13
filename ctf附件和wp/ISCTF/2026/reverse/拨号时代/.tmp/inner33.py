"""内层 D6O1：按 Host.java 字面顺序重扫（patchCtx = sha("D6PATCH\\0" + nonce32 + sha(priv) + state16 + collect32)）。

关键更正（Host.java 逐字）：
  patchContext(str,str2,str3,str4) -> sha("D6PATCH\\0", hex4, sha(hex(str)), hex2, hex3)
  relay 调用 patch_context(rec.key, rec.state, collect32, rec.nonce)
  => str=key, str2=state(16), str3=collect32(32), str4=nonce(32)
  => patchCtx = sha(b"D6PATCH\\0" + nonce32 + sha(priv) + state16 + collect32)

open 映射：
  Host.open(str=key, str2=state16, str3=material32, str4=capture16,
            str5=pack8, str6=collect32, str7=envelope, str8=patchCtx32)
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
PRIV = open('.tmp/priv.der', 'rb').read()
SHA_PRIV = SHA(PRIV)

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
trace0 = d[52:52 + tl0]
sess0 = d[52 + tl0:52 + tl0 + sl0]
t = parse_trace(trace0)
NONCE32 = t['nonce']
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
SHA_DIAG = SHA(DIAG)
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()

# 内层 D6O1 解析
env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
nonce12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
ct, tg = body[:-16], body[-16:]
assert env[:4] == b'D6O1'
print('inner ct=%d tag=%s nonce=%s' % (len(ct), tg.hex(), nonce12.hex()))

cal = sorted(t['cals'], key=lambda x: x['rnd'])
obs = sorted(t['obs'], key=lambda x: x['rnd'])
PKS = lambda rows, k: b''.join(struct.pack('<II', r['rnd'], r[k]) for r in rows)
PAIRS = {}


def add(name, buf):
    if isinstance(buf, bytes) and len(buf) == 32:
        PAIRS[name] = buf


# collect32 候选：各种 4 条 round/stimulus 或 round/known 打包
add('obs_0_3', PKS(obs[0:4], 'stim'))
add('obs_16_19', PKS(obs[16:20], 'stim'))
add('obs_ge16', PKS([r for r in obs if r['rnd'] >= 16], 'stim'))
add('obs_last4', PKS(obs[-4:], 'stim'))
add('cal_0_3', PKS(cal[0:4], 'known'))
add('cal_8_11', PKS(cal[8:12], 'known'))
add('cal_12_15', PKS(cal[0:4], 'known'))
add('obs_rev_0_3', PKS(list(reversed(obs))[0:4], 'stim'))
# 8 条 4 字节？不太可能；再放 sha 派生
add('sha_calobs', SHA(PKS(cal, 'known') + PKS(obs, 'stim')))
add('sha_obscal', SHA(PKS(obs, 'stim') + PKS(cal, 'known')))
add('sha_obs_n', SHA(PKS(obs, 'stim') + NONCE32))
add('Mout', M_OUT)
add('Min', M_IN)
add('sha_Mout', SHA(M_OUT))
add('sha_tr', SHA(trace0))
# 会话 payload 里 32B 对齐窗口
pay = sess0[128:399]
for i in range(0, len(pay) - 31):
    add('pay%03d' % i, pay[i:i + 32])

print('collect 候选 %d' % len(PAIRS))

P16 = {'hint': hint0, 'cap': cap0, 'zero': bytes(16)}
P32 = {'Mout': M_OUT, 'Min': M_IN}
P8 = {'199_114': struct.pack('<II', 199, 114),
      '180_114': struct.pack('<II', 180, 114),
      '199_180': struct.pack('<II', 199, 180)}
ARG5 = {'armed': GATE0, 'raw': b'', 'zero': bytes(32)}

tried = hits = 0
for (s16n, s16), (m32n, m32), (c16n, c16), (p8n, p8), (coln, col) in itertools.product(
        P16.items(), P32.items(), list(P16.items()), P8.items(), PAIRS.items()):
    if len(c16) != 16:
        continue
    patch = SHA(b'D6PATCH\x00' + NONCE32 + SHA_PRIV + s16 + col)
    for a5n in ('armed', 'raw', 'patched'):
        if a5n == 'armed':       # armed 时第 5 参先 XOR armed key
            a5 = bytes(x ^ y for x, y in zip(patch, GATE0))
        elif a5n == 'raw':       # 未 armed（第 5 参必须全零 —— 这里放 patch 只当探测）
            a5 = patch
        else:                    # 第 5 参本身就是 patch（假设 armed 目标是 patch 而非参数）
            a5 = bytes(x ^ y for x, y in zip(patch, col))
        try:
            g = gatelib.gate(s16, m32, col, c16, a5)
        except AssertionError:
            continue
        key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
        aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
        tried += 1
        pt = gcm_decrypt(key, nonce12, ct, tg, aad)
        if pt is not None:
            hits += 1
            print('HIT state=%s mat=%s cap=%s pack=%s col=%s a5=%s' % (s16n, m32n, c16n, p8n, coln, a5n))
            print('   ', pt)
print('tried=%d hits=%d' % (tried, hits))
