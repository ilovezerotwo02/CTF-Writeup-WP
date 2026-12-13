"""内层 D6O1：角色指派（assignment）维度的搜索。

之前一直固定 hex3=material / hex6=collect / hex2=state / hex4=capture。
但 Host.open 只校验长度（16/32/16/8/32/32），而 material 与 collect 都是 32B、
state 与 capture 都是 16B —— 指派写反了不会报错，只会静默算错 key。
这里把 4 个角色在 (16B 对, 32B 对) 上做全排列。
"""
import hashlib
import itertools
import struct
import sys
import time

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
import model93
from aesgcm import gcm_decrypt
from chain_all import parse_trace
from segchain import parse_hold

SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
ARMED = bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
A = r'.tmp\apk'

PRIV = open('.tmp/priv.der', 'rb').read()
SHA_PRIV = SHA(PRIV)
d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
tr = d[52:52 + tl0]
se = d[52 + tl0:52 + tl0 + sl0]
t = parse_trace(tr)
NONCE32 = t['nonce']
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
SHA_DIAG = SHA(DIAG)
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()
SID = bytes.fromhex('95a6d606576a711b476000b3024488aa')   # JSON 里的 session_id

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
NONCE12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
CT, TG = body[:-16], body[-16:]

obs = sorted(t['obs'], key=lambda x: x['rnd'])
cal = sorted(t['cals'], key=lambda x: x['rnd'])


def chain(seed, rows):
    st = list(struct.unpack('<4I', seed))
    for x in rows:
        _, st = model93.samp93(x['rnd'], x['stim'], st)
    return st


st20 = chain(hint0, obs)
hold = parse_hold(A + r'\assets\diagnostic_trace.bin')[3]
st24 = chain(struct.pack('<4I', *st20), hold)

# ---------------- 16B 池 ----------------
S16 = {}


def add16(name, b):
    if len(b) == 16:
        S16[name] = b


add16('hint', hint0)
add16('chain20', struct.pack('<4I', *st20))
add16('chain24', struct.pack('<4I', *st24))
add16('cap', cap0)
add16('sid', SID)
add16('Mout_lo', M_OUT[:16])
add16('Mout_hi', M_OUT[16:])
add16('Min_lo', M_IN[:16])
add16('Min_hi', M_IN[16:])
add16('n32_lo', NONCE32[:16])
add16('n32_hi', NONCE32[16:])
add16('tr32', tr[32:48])
add16('diag0', DIAG[:16])
add16('zeros', bytes(16))
for i in range(0, len(tr) - 15, 16):
    add16('tr@%03d' % i, tr[i:i + 16])
for i in range(0, len(se) - 15, 16):
    add16('se@%03d' % i, se[i:i + 16])

# ---------------- 32B 池 ----------------


def pk(rows, k1, k2):
    return b''.join(struct.pack('<II', r[k1], r[k2]) for r in rows)


COL = {}


def add32(name, b):
    if len(b) == 32:
        COL[name] = b


add32('Mout', M_OUT)
add32('Min', M_IN)
add32('zeros', bytes(32))
add32('hold_rs', pk(hold, 'rnd', 'stim'))
add32('obs_rs_0', pk(obs[0:4], 'rnd', 'stim'))
add32('obs_rs_16', pk(obs[16:20], 'rnd', 'stim'))
add32('obs_rs_last', pk(obs[-4:], 'rnd', 'stim'))
add32('cal_rk_0', pk(cal[0:4], 'rnd', 'known'))
add32('cal_rk_8', pk(cal[8:12], 'rnd', 'known'))
add32('obs_rc_0', pk(obs[0:4], 'rnd', 'cap'))
add32('hold_rc', pk(hold, 'rnd', 'cap'))
for nm, buf in (('tr', tr), ('se', se), ('diag', DIAG), ('Mout', M_OUT),
                ('Min', M_IN), ('se_tail', se[399:])):
    for i in range(0, max(1, len(buf) - 31), 8):
        add32('%s@%d' % (nm, i), buf[i:i + 32])
for nm, buf in (('tr', tr), ('se', se), ('diag', DIAG), ('Mout', M_OUT),
                ('Min', M_IN), ('tr_se', tr + se), ('se_tr', se + tr),
                ('tr_n', tr + NONCE32), ('n_tr', NONCE32 + tr)):
    add32('sha_' + nm, SHA(buf))

print('16B=%d 32B=%d' % (len(S16), len(COL)))

PACKS = {
    '180_114': struct.pack('<II', 180, 114),
    '199_114': struct.pack('<II', 199, 114),
    '114_180': struct.pack('<II', 114, 180),
    'zero8': bytes(8),
}


def run(s16, m32, col, c16, p8, a5mode):
    patch = SHA(b'D6PATCH\x00' + NONCE32 + SHA_PRIV + s16 + col)
    if a5mode == 0:
        a5 = bytes(a ^ b for a, b in zip(patch, ARMED))
    elif a5mode == 1:
        a5 = patch
    else:
        a5 = bytes(a ^ b for a, b in zip(patch, col))
    g = gatelib.gate(s16, m32, col, c16, a5)
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)


def main():
    t0 = time.time()
    tried = hits = 0
    # 16B 角色：hex2(pr) 与 hex4(cap) 互换；32B 角色：hex3(mat) 与 hex6(col) 互换
    for sname, sval in S16.items():
        for cname, cval in S16.items():
            for mname, mval in COL.items():
                for lname, lval in COL.items():
                    for pn, p8 in PACKS.items():
                        for am in (0, 1):
                            # 指派 A：hex2=sval hex3=mval hex6=lval hex4=cval
                            tried += 1
                            pt = run(sval, mval, lval, cval, p8, am)
                            if pt:
                                hits += 1
                                print('HIT A hex2=%s hex3=%s hex6=%s hex4=%s pack=%s a5=%d'
                                      % (sname, mname, lname, cname, pn, am))
                                print('   pt =', pt)
                            # 指派 B：hex3 与 hex6 互换
                            tried += 1
                            pt = run(sval, lval, mval, cval, p8, am)
                            if pt:
                                hits += 1
                                print('HIT B hex2=%s hex3=%s hex6=%s hex4=%s pack=%s a5=%d'
                                      % (sname, lname, mname, cname, pn, am))
                                print('   pt =', pt)
                            if tried % 50000 == 0:
                                print('  ..%d  %.0fs' % (tried, time.time() - t0), flush=True)
                        if hits:
                            return
    print('tried=%d hits=%d %.0fs' % (tried, hits, time.time() - t0))


if __name__ == '__main__':
    main()
