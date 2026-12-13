#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""inner53: gate=0 假设 + patch 用 session 32B nonce。
Host.open: gate = Bridge.gate(hex2,hex3,hex6,hex4,hex8)
  Bridge.gate 在 armed 时把第 5 参 XOR ARMED 再比；只有结果 == ARMED 才走真路径，
  否则返回全零 32 字节。由于 patchCtx = sha256(...) 不可能是 ARMED（哈希碰撞），
  实际运行时 gate 恒为 32 个 0。
  同时 rec.nonce 按规格「该会话nonce[32]」= session[16:48]。
"""
import sys, os, struct, hashlib, itertools

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import aesgcm  # noqa
import gatelib  # noqa
import chain_all  # noqa
import segchain  # noqa

APK = os.path.join(HERE, 'apk', 'assets')
BS = open(os.path.join(APK, 'backup_session.bin'), 'rb').read()
DIAG = open(os.path.join(APK, 'diagnostic_trace.bin'), 'rb').read()
FW = open(os.path.join(APK, 'dsp_handler.bin'), 'rb').read()
POOL = open(os.path.join(APK, 'pool.snapshot'), 'rb').read()
CONT = open(os.path.join(HERE, 'contents0.bin'), 'rb').read()
MINNER = open(os.path.join(HERE, 'Minner.bin'), 'rb').read()
PRIV = open(os.path.join(HERE, 'priv.der'), 'rb').read()

SHA_DIAG = hashlib.sha256(DIAG).digest()
SHA_FW = hashlib.sha256(FW).digest()
SHA_PRIV = hashlib.sha256(PRIV).digest()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
ARMED = bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')

# ---- 解析 rec0 ----
assert BS[:8] == b'D5ARCH\x00\x00'
cap0 = BS[12:28]
hint0 = BS[28:44]
tl0, sl0 = struct.unpack_from('<2I', BS, 44)
tr = BS[52:52 + tl0]
se = BS[52 + tl0:52 + tl0 + sl0]
assert se[80:96] == cap0, 'capture mismatch'
assert se[48:80] == hashlib.sha256(tr).digest(), 'trace digest mismatch'
NONCE32 = se[16:48]
assert NONCE32 == tr[32:64]
ENDOFF = struct.unpack_from('<I', se, 96)[0]
TAIL = se[ENDOFF:]            # ENV4 + ...
PAY = se[:ENDOFF]

# 内层 D6O1
assert CONT[:4] == b'D6O1'
rsalen = struct.unpack_from('<H', CONT, 4)[0]
p = 6 + rsalen
N12 = CONT[p:p + 12]
gl = struct.unpack_from('<H', CONT, p + 12)[0]
body = CONT[p + 14:p + 14 + gl]
CT = body[:37]
TG = body[37:53]
assert len(TG) == 16

print('cap0     ', cap0.hex())
print('nonce32  ', NONCE32.hex())
print('n12      ', N12.hex())
print('cr/lost  ', tr[64:80].hex())
print('ENDOFF   ', ENDOFF, 'tail', len(TAIL))

# ---- 0x93 链状态 ----
def chain_states(t, hold_rows, seed):
    obs = sorted(chain_all.parse_trace(t)['obs'], key=lambda x: x['rnd'])
    st = list(seed)
    states = [b''.join(int(w).to_bytes(4, 'little') for w in st)]
    for x in obs:
        s, st = chain_all.samp93(x['rnd'], x['stim'], st)
        states.append(b''.join(int(w).to_bytes(4, 'little') for w in st))
    for x in hold_rows:
        s, st = chain_all.samp93(x['rnd'], x['stim'], st)
        states.append(b''.join(int(w).to_bytes(4, 'little') for w in st))
    return states

hint_words = list(struct.unpack('<4I', hint0))
CH = chain_states(tr, [], hint_words)
mg, cnt, start, hold_rows = segchain.parse_hold(os.path.join(APK, 'diagnostic_trace.bin'))
held = chain_states(tr, hold_rows, hint_words)
print('chain20  ', CH[-1].hex())
print('chain24  ', held[-1].hex())

# ---- 候选池 ----
S16 = {}
for i, v in enumerate(CH):
    S16['ch%02d' % i] = v
for i, v in enumerate(held[len(CH) - 1:], len(CH) - 1):
    S16['hd%02d' % i] = v
S16['hint0'] = hint0
S16['cap0'] = cap0
S16['n32a'] = NONCE32[:16]
S16['n32b'] = NONCE32[16:]
S16['lost'] = tr[64:80]
S16['shdiag'] = SHA_DIAG[:16]
S16['shfw'] = SHA_FW[:16]
for off in range(0, len(se) - 15, 8):
    S16['se%03x' % off] = se[off:off + 16]

M32 = {
    'mout': M_OUT,
    'min': MINNER,
    'shdiag': SHA_DIAG,
    'shfw': SHA_FW,
    'shpriv': SHA_PRIV,
    'shtr': hashlib.sha256(tr).digest(),
    'shse': hashlib.sha256(se).digest(),
    'shcont': hashlib.sha256(CONT).digest(),
    'hhint': hashlib.sha256(hint0).digest(),
    'hn32': hashlib.sha256(NONCE32).digest(),
    'ch20h': hashlib.sha256(CH[-1]).digest(),
    'ch24h': hashlib.sha256(held[-1]).digest(),
    'n32x2': NONCE32,
    'ch20p': CH[-1] + CH[-1],
    'ch24p': held[-1] + held[-1],
}

# collect32 候选：真正按 relay.lua proto2 语义（每项 pack('<I4I4', round, stimulus)）
def obs_pack(rows):
    return b''.join(struct.pack('<II', x['rnd'], x['stim']) for x in rows)

obs = sorted(chain_all.parse_trace(tr)['obs'], key=lambda x: x['rnd'])
cal = chain_all.parse_trace(tr)['cals']
o8 = obs_pack(obs)
h8 = obs_pack(hold_rows)
oh8 = o8 + h8
COL = {}
for nm, blob in (('o8', o8), ('h8', h8), ('oh8', oh8)):
    COL[nm + '_0'] = blob[:32]
    COL[nm + '_l'] = blob[-32:]
    COL[nm + '_s'] = hashlib.sha256(blob).digest()
COL['osh'] = hashlib.sha256(o8 + h8 + NONCE32).digest()
COL['oh1'] = hashlib.sha256(b''.join(struct.pack('<IIII', x['rnd'], x['stim'], x['port'], x['cap']) for x in obs)).digest()
COL['o135'] = hashlib.sha256(o8 + b'\x00' * 7).digest()
COL['mout'] = M_OUT
COL['min'] = MINNER

CAP = {'cap0': cap0, 'lost': tr[64:80], 'n32a': NONCE32[:16], 'n32b': NONCE32[16:],
       'shtr0': hashlib.sha256(tr).digest()[:16], 'shpriv': SHA_PRIV[:16]}

PACK = {'199_114': struct.pack('<II', 199, 114), '180_114': struct.pack('<II', 180, 114),
        '114_180': struct.pack('<II', 114, 180), '180_199': struct.pack('<II', 180, 199)}

ZERO32 = b'\x00' * 32
ENVCACHE = []


def try_one(s16, m32, col, c16, p8, use_gate_zero, env):
    patch = hashlib.sha256(b'D6PATCH\x00' + NONCE32 + SHA_PRIV + s16 + col).digest()
    if use_gate_zero:
        g = ZERO32
    else:
        g = gatelib.gate(s16, m32, col, c16, patch)
    key = hashlib.sha256(b'DIAL6-OUTER\x00' + MINNER + s16 + m32 + SHA_DIAG + col + g + patch).digest()
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return aesgcm.gcm_decrypt(key, N12, CT, TG, aad)


tried = 0
hits = []
combos = len(S16) * len(M32) * len(COL) * len(CAP) * len(PACK) * 2
print('pool S16=%d M32=%d COL=%d CAP=%d PACK=%d => %d' % (
    len(S16), len(M32), len(COL), len(CAP), len(PACK), combos))

for gz in (1, 0):
    for pn, p8 in PACK.items():
        for cn, c16 in CAP.items():
            for ln, col in COL.items():
                for mn, m32 in M32.items():
                    for sn, s16 in S16.items():
                        tried += 1
                        if tried % 20000 == 0:
                            print('  ..%d' % tried)
                        pt = try_one(s16, m32, col, c16, p8, gz, None)
                        if pt is not None:
                            print('HIT gz=%d pack=%s cap=%s col=%s m32=%s s16=%s' % (gz, pn, cn, ln, mn, sn))
                            print('   ', pt)
                            hits.append((gz, pn, cn, ln, mn, sn, pt))

print('tried=%d hits=%d' % (tried, len(hits)))
for h in hits:
    print(h)
