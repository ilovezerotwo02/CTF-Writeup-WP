"""内层 D6O1：collect32 派生族 + 关键角色固定/小范围。"""
import hashlib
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
N32 = t['nonce']
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
FW = open(A + r'\assets\dsp_handler.bin', 'rb').read()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()
SID = bytes.fromhex('95a6d606576a711b476000b3024488aa')
SESSKEY = bytes.fromhex('bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')
SHA_TR, SHA_FW, SHA_DIAG = SHA(tr), SHA(FW), SHA(DIAG)
K_OUT = SHA(b'DIAL4-ENVELOPE\x00' + M_OUT + N32 + SHA_FW + SHA_TR)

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
    return struct.pack('<4I', *st)


CH20 = chain(hint0, obs)
hold = parse_hold(A + r'\assets\diagnostic_trace.bin')[3]
CH24 = chain(CH20, hold)


def pk(rows, k1, k2):
    return b''.join(struct.pack('<II', r[k1], r[k2]) for r in rows)


# ---- collect32 候选：从 (priv, state, nonce) 派生 + 行打包 ----
def col_cands(s16):
    out = {}
    P = PRIV
    for name, body_b in (
        ('sha_p_s_n', SHA(P, s16, N32)),
        ('sha_p_n_s', SHA(P, N32, s16)),
        ('sha_s_n_p', SHA(s16, N32, P)),
        ('sha_n_s_p', SHA(N32, s16, P)),
        ('sha_s_n', SHA(s16, N32)),
        ('sha_n_s', SHA(N32, s16)),
        ('sha_ps_n', SHA(SHA(P, s16), N32)),
        ('sha_psn_0', SHA(b'D6COLLECT\x00', P, s16, N32)),
        ('sha_sn_0', SHA(b'D6COLLECT\x00', s16, N32)),
        ('sha_c_0', SHA(b'COLLECT\x00', s16, N32)),
        ('sha_d6c', SHA(b'D6COLLECT', s16, N32)),
        ('sha_key_s_n', SHA(b'D6-KEYTAB v3', s16, N32)),
        ('sha_chain', SHA(b'D6CHAIN\x00', s16, N32)),
        ('sha_obs', SHA(pk(obs, 'rnd', 'stim'))),
        ('sha_obs_n', SHA(pk(obs, 'rnd', 'stim'), N32)),
        ('sha_cal', SHA(pk(cal, 'rnd', 'known'))),
        ('sha_cal_n', SHA(pk(cal, 'rnd', 'known'), N32)),
        ('sha_hold', SHA(pk(hold, 'rnd', 'stim'))),
        ('sha_tr_se', SHA(tr, se)),
        ('sha_tr', SHA_TR),
        ('sha_se', SHA(se)),
    ):
        out[name] = body_b
    # 行打包：不同 4 行子集
    out['obs04_rs'] = pk(obs[0:4], 'rnd', 'stim')
    out['obs_16_20_rs'] = pk(obs[16:20], 'rnd', 'stim')
    out['obs_last4_rs'] = pk(obs[-4:], 'rnd', 'stim')
    out['obs04_rc'] = pk(obs[0:4], 'rnd', 'cap')
    out['obs04_sc'] = pk(obs[0:4], 'stim', 'cap')
    out['hold_rs'] = pk(hold, 'rnd', 'stim')
    out['cal04_rk'] = pk(cal[0:4], 'rnd', 'known')
    out['cal_last4_rk'] = pk(cal[-4:], 'rnd', 'known')
    out['cal04_kr'] = pk(cal[0:4], 'known', 'rnd')
    out['mix_ob4cal4'] = pk(obs[0:2], 'rnd', 'stim') + pk(cal[0:2], 'rnd', 'known')
    return {k: v for k, v in out.items() if len(v) == 32}


STATE = {'hint': hint0, 'ch20': CH20, 'ch24': CH24, 'cap': cap0, 'sid': SID,
         'lost': tr[64:80], 'se0': se[0:16], 'mout_lo': M_OUT[:16],
         'mout_hi': M_OUT[16:], 'min_lo': M_IN[:16], 'min_hi': M_IN[16:]}
STATE = {k: v for k, v in STATE.items() if len(v) == 16}

MAT = {'mout': M_OUT, 'min': M_IN, 'shatr': SHA_TR, 'shafw': SHA_FW,
       'shadiag': SHA_DIAG, 'n32': N32, 'kout': K_OUT, 'sesskey': SESSKEY,
       'shamout': SHA(M_OUT), 'shamin': SHA(M_IN)}
MAT = {k: v for k, v in MAT.items() if len(v) == 32}

CAP = {'cap': cap0, 'sid': SID, 'lost': tr[64:80], 'se0': se[0:16],
       'hint': hint0, 'zero': bytes(16)}

PACKS = {'180_114': struct.pack('<II', 180, 114),
         '199_114': struct.pack('<II', 199, 114),
         '114_180': struct.pack('<II', 114, 180)}


def run(s16, m32, col, c16, p8, a5mode):
    patch = SHA(b'D6PATCH\x00' + N32 + SHA_PRIV + s16 + col)
    a5 = bytes(a ^ b for a, b in zip(patch, ARMED)) if a5mode == 0 else patch
    g = gatelib.gate(s16, m32, col, c16, a5)
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)


def main():
    t0 = time.time()
    tried = hits = 0
    # 阶段1：collect 派生族 × 固定角色（hint/M_OUT/cap0），快
    COL0 = col_cands(hint0)
    print('COL0=%d' % len(COL0), flush=True)
    for cn, col in COL0.items():
        for pn, p8 in PACKS.items():
            for am in (0, 1):
                tried += 1
                pt = run(hint0, M_OUT, col, cap0, p8, am)
                if pt:
                    print('HIT1 col=%s pack=%s a5=%d' % (cn, pn, am))
                    print('   pt =', pt)
                    return
    print('phase1 tried=%d %.1fs' % (tried, time.time() - t0), flush=True)

    # 阶段2：state×material×collect(hint 派生)×capture×pack×a5
    for sn, s16 in STATE.items():
        CL = col_cands(s16)
        for mn, m32 in MAT.items():
            for cn, col in CL.items():
                for x16n, x16 in CAP.items():
                    for pn, p8 in PACKS.items():
                        for am in (0, 1):
                            tried += 1
                            pt = run(s16, m32, col, x16, p8, am)
                            if pt:
                                print('HIT2 st=%s mat=%s col=%s cap=%s pack=%s a5=%d'
                                      % (sn, mn, cn, x16n, pn, am))
                                print('   pt =', pt)
                                return
                            if tried % 20000 == 0:
                                print('  ..%d %.0fs' % (tried, time.time() - t0), flush=True)
    print('tried=%d hits=%d %.0fs' % (tried, hits, time.time() - t0))


main()
