"""内层 D6O1：精选角色池 × 角色互换（curated role assignment）。

Host.open 参数：hex2(16) hex3(32) hex4(16) hex5(8) hex6(32) hex8(32)
relay.lua 映射：hex2=state16  hex3=material32  hex4=capture16  hex5=pack8  hex6=collect32
hex8 = patchCtx = sha(b"D6PATCH\\0" + nonce32 + sha(priv) + state16 + collect32)
"""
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
NONCE32 = t['nonce']
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
FW = open(A + r'\assets\dsp_handler.bin', 'rb').read()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()
SID = bytes.fromhex('95a6d606576a711b476000b3024488aa')
SESSKEY = bytes.fromhex('bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')
SHA_TR, SHA_FW, SHA_DIAG = SHA(tr), SHA(FW), SHA(DIAG)
K_OUT = SHA(b'DIAL4-ENVELOPE\x00' + M_OUT + NONCE32 + SHA_FW + SHA_TR)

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


S16 = {
    'hint': hint0, 'ch20': CH20, 'ch24': CH24, 'cap': cap0, 'sid': SID,
    'lost': tr[64:80], 'tlost': se[96:112],
    'mout_lo': M_OUT[:16], 'mout_hi': M_OUT[16:],
    'min_lo': M_IN[:16], 'min_hi': M_IN[16:],
    'n32lo': NONCE32[:16], 'n32hi': NONCE32[16:],
    'tr@32': tr[32:48], 'tr@48': tr[48:64], 'tr@64': tr[64:80],
    'diag0': DIAG[:16], 'diag64': DIAG[64:80],
    'zero16': bytes(16),
}
S16 = {k: v for k, v in S16.items() if len(v) == 16}

M32 = {
    'mout': M_OUT, 'min': M_IN, 'shatr': SHA_TR, 'shafw': SHA_FW,
    'shadiag': SHA_DIAG, 'n32': NONCE32, 'kout': K_OUT, 'sesskey': SESSKEY,
    'shamout': SHA(M_OUT), 'shamin': SHA(M_IN), 'trse': SHA(tr + se),
    'zero32': bytes(32),
}
M32 = {k: v for k, v in M32.items() if len(v) == 32}

COL = {
    'hold_rs': pk(hold, 'rnd', 'stim'),
    'obs_rs_0': pk(obs[0:4], 'rnd', 'stim'),
    'obs_rs_16': pk(obs[16:20], 'rnd', 'stim'),
    'obs_rs_last': pk(obs[-4:], 'rnd', 'stim'),
    'cal_rk_0': pk(cal[0:4], 'rnd', 'known'),
    'cal_rk_8': pk(cal[8:12], 'rnd', 'known'),
    'obs_rc_0': pk(obs[0:4], 'rnd', 'cap'),
    'mout': M_OUT, 'min': M_IN, 'shatr': SHA_TR, 'shafw': SHA_FW,
    'n32': NONCE32, 'zeros': bytes(32),
}
COL = {k: v for k, v in COL.items() if len(v) == 32}

PACKS = {'180_114': struct.pack('<II', 180, 114),
         '199_114': struct.pack('<II', 199, 114),
         'seq114_op180_be': struct.pack('>II', 180, 114)}

print('S16=%d M32=%d COL=%d PACK=%d  => combos=%d'
      % (len(S16), len(M32), len(COL), len(PACKS),
         len(S16) * len(M32) * len(S16) * len(COL) * len(PACKS) * 2))


def run(s16, m32, col, c16, p8, a5mode):
    patch = SHA(b'D6PATCH\x00' + NONCE32 + SHA_PRIV + s16 + col)
    a5 = bytes(a ^ b for a, b in zip(patch, ARMED)) if a5mode == 0 else patch
    g = gatelib.gate(s16, m32, col, c16, a5)
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)


def main():
    t0 = time.time()
    tried = hits = 0
    for sn, s16 in S16.items():
        for mn, m32 in M32.items():
            for cn, col in COL.items():
                for pn, p8 in PACKS.items():
                    for am in (0, 1):
                        for cname, c16 in S16.items():
                            tried += 1
                            pt = run(s16, m32, col, c16, p8, am)
                            if pt:
                                hits += 1
                                print('HIT hex2=%s hex3=%s hex6=%s hex4=%s pack=%s a5=%d'
                                      % (sn, mn, cn, cname, pn, am))
                                print('   pt =', pt)
                                return
                            if tried % 25000 == 0:
                                print('  ..%d %.0fs' % (tried, time.time() - t0), flush=True)
    print('tried=%d hits=%d %.0fs' % (tried, hits, time.time() - t0))


if __name__ == '__main__':
    main()
