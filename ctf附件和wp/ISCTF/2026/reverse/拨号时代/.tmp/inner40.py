"""内层 D6O1：最后一轮定向 sweep —— 把 pool.snapshot/libdial.so 里剩下的「半成品材料」
（session.key、session.mask、envelope.pending）当作 hex2/hex4/hex6 的候选，
并对 patchCtx 与 AAD 做结构性变体。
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
SHA_TR, SHA_FW, SHA_DIAG = SHA(tr), SHA(FW), SHA(DIAG)
K_OUT = SHA(b'DIAL4-ENVELOPE\x00' + M_OUT + NONCE32 + SHA_FW + SHA_TR)

SESSKEY = bytes.fromhex('bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')
MASK16 = bytes.fromhex('b0b406495d7c6d9fba1f3c77591c84cf')
ENVP16 = bytes.fromhex('b62ddbbd4835a2e7bec24ef6bc000b37')
BLOB = open('.tmp/legacy_blob.bin', 'rb').read()

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
NONCE12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
CT, TG = body[:-16], body[-16:]
RSA_CT = env[6:6 + rl]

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
    'mask16': MASK16, 'envp16': ENVP16,
    'sk_lo': SESSKEY[:16], 'sk_hi': SESSKEY[16:],
    'mout_lo': M_OUT[:16], 'mout_hi': M_OUT[16:],
    'n32lo': NONCE32[:16], 'n32hi': NONCE32[16:],
    'tr32': tr[32:48], 'diag0': DIAG[:16],
    'zero16': bytes(16),
}
S16 = {k: v for k, v in S16.items() if len(v) == 16}

M32 = {
    'mout': M_OUT, 'min': M_IN, 'sesskey': SESSKEY, 'shatr': SHA_TR,
    'shadiag': SHA_DIAG, 'kout': K_OUT, 'n32': NONCE32, 'zero32': bytes(32),
}
M32 = {k: v for k, v in M32.items() if len(v) == 32}

COL = {
    'hold_rs': pk(hold, 'rnd', 'stim'),
    'obs_rs_0': pk(obs[0:4], 'rnd', 'stim'),
    'obs_rs_16': pk(obs[16:20], 'rnd', 'stim'),
    'cal_rk_0': pk(cal[0:4], 'rnd', 'known'),
    'cal_rk_8': pk(cal[8:12], 'rnd', 'known'),
    'obs_rc_0': pk(obs[0:4], 'rnd', 'cap'),
    'mout': M_OUT, 'min': M_IN, 'sesskey': SESSKEY, 'shatr': SHA_TR,
    'mask16x2': MASK16 + MASK16, 'envp16x2': ENVP16 + ENVP16,
    'mask_envp': MASK16 + ENVP16, 'envp_mask': ENVP16 + MASK16,
    'zeros': bytes(32),
}
COL = {k: v for k, v in COL.items() if len(v) == 32}

PACKS = {'180_114': struct.pack('<II', 180, 114),
         '199_114': struct.pack('<II', 199, 114)}


def patchctx(s16, col, variant):
    if variant == 0:          # Host.patchContext 官方序：hex4 | sha(priv) | hex2 | hex3
        return SHA(b'D6PATCH\x00' + col + SHA_PRIV + s16 + NONCE32)
    if variant == 1:          # collect 用会话 nonce 之外的值
        return SHA(b'D6PATCH\x00' + col + SHA_PRIV + s16 + NONCE32[:32])
    if variant == 2:          # hex3 用 collect，hex4 用 s16
        return SHA(b'D6PATCH\x00' + s16 + SHA_PRIV + col + NONCE32)
    return SHA(b'D6PATCH\x00' + col + SHA_PRIV + s16)


AADV = {
    'official': lambda c16, p8: b'D6ENV\x00' + c16 + p8 + SHA_DIAG,
    'no_pack': lambda c16, p8: b'D6ENV\x00' + c16 + SHA_DIAG,
    'with_n32': lambda c16, p8: b'D6ENV\x00' + c16 + p8 + SHA_DIAG + NONCE32,
    'with_rct': lambda c16, p8: b'D6ENV\x00' + c16 + p8 + SHA_DIAG + RSA_CT,
}


def run(s16, m32, col, c16, p8, a5mode, pcv, an):
    patch = patchctx(s16, col, pcv)
    a5 = bytes(a ^ b for a, b in zip(patch, ARMED)) if a5mode == 0 else patch
    try:
        g = gatelib.gate(s16, m32, col, c16, a5)
    except Exception:
        return None
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    return gcm_decrypt(key, NONCE12, CT, TG, AADV[an](c16, p8))


def main():
    t0 = time.time()
    tried = hits = 0
    total = len(S16) ** 2 * len(M32) * len(COL) * len(PACKS) * 2 * 4 * 4
    print('S16=%d M32=%d COL=%d  total=%d' % (len(S16), len(M32), len(COL), total))
    for sn, s16 in S16.items():
        for cn, col in COL.items():
            for mn, m32 in M32.items():
                for pn, p8 in PACKS.items():
                    for cname, c16 in S16.items():
                        for am in (0, 1):
                            for pcv in (0,):
                                for an in ('official',):
                                    tried += 1
                                    pt = run(s16, m32, col, c16, p8, am, pcv, an)
                                    if pt:
                                        hits += 1
                                        print('HIT hex2=%s hex3=%s hex6=%s hex4=%s pack=%s a5=%d '
                                              'pc=%d aad=%s' % (sn, mn, cn, cname, pn, am, pcv, an))
                                        print('   pt =', pt)
                                        print('   hex=', pt.hex())
                                        return
                    if tried % 20000 == 0:
                        print('  ..%d/%d %.0fs' % (tried, total, time.time() - t0), flush=True)
    print('tried=%d hits=%d %.0fs' % (tried, hits, time.time() - t0))


if __name__ == '__main__':
    main()
