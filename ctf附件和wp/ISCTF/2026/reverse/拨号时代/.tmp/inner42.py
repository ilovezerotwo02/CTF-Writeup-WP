"""内层 D6O1：修正 patchContext —— patch 里用的是 SHA256(rec.key) 而不是 SHA256(私钥)。

Host.patchContext(str,str2,str3,str4) 返回
    hex( SHA256( "D6PATCH\\0" | hex(str4) | SHA256(hex(str)) | hex(str2) | hex(str3) ) )
proto3 调用 patch_context(rec.key, rec.state, collect32, rec.nonce)  =>
    patch = SHA256( b"D6PATCH\\0" + rec.nonce32 + SHA256(rec.key字节) + rec.state16 + collect32 )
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
MASK16 = bytes.fromhex('b0b406495d7c6d9fba1f3c77591c84cf')
ENVP16 = bytes.fromhex('b62ddbbd4835a2e7bec24ef6bc000b37')
SHA_TR, SHA_FW, SHA_DIAG = SHA(tr), SHA(FW), SHA(DIAG)

# keytab 8 槽
BLOB = open('.tmp/legacy_blob.bin', 'rb').read()
NAMES = [b'D6-KEYTAB v3', b'session.key[0]', b'session.key[1]', b'nightly:2f9a',
         b'relay.slot', b'envelope.sealed', b'channel.hkdf', b'legacy.mode=off']
KTAB = {}
pos = 0
for nm in NAMES:
    i = BLOB.find(nm, pos)
    hx = BLOB[i + len(nm) + 1:i + len(nm) + 65]
    KTAB[nm.decode()] = bytes.fromhex(hx.decode())
    pos = i + len(nm) + 66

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
CH0 = hint0


def pk(rows, k1, k2):
    return b''.join(struct.pack('<II', r[k1], r[k2]) for r in rows)


# ---- SHA256(rec.key) 候选：patchContext 里的 "sha(hex(str))" ----
SHAKEY = {
    'sesskey': SHA(SESSKEY),
    'priv': SHA(PRIV),
    'k_v3': SHA(KTAB['D6-KEYTAB v3']),
    'k_sk0': SHA(KTAB['session.key[0]']),
    'k_sk1': SHA(KTAB['session.key[1]']),
    'k_nightly': SHA(KTAB['nightly:2f9a']),
    'k_relay': SHA(KTAB['relay.slot']),
    'k_sealed': SHA(KTAB['envelope.sealed']),
    'k_hkdf': SHA(KTAB['channel.hkdf']),
    'k_legacy': SHA(KTAB['legacy.mode=off']),
    'sk0sk1': SHA(KTAB['session.key[0]'] + KTAB['session.key[1]']),
    'sk1sk0': SHA(KTAB['session.key[1]'] + KTAB['session.key[0]']),
    'raw_sesskey': SESSKEY,
    'raw_k_v3': KTAB['D6-KEYTAB v3'],
}

S16 = {'hint': hint0, 'ch20': CH20, 'ch24': CH24, 'cap': cap0, 'sid': SID,
       'mask': MASK16, 'envp': ENVP16, 'mout_lo': M_OUT[:16], 'mout_hi': M_OUT[16:],
       'n32lo': N32[:16], 'n32hi': N32[16:], 'sk_lo': SESSKEY[:16], 'sk_hi': SESSKEY[16:]}
S16 = {k: v for k, v in S16.items() if len(v) == 16}

M32 = {'mout': M_OUT, 'min': M_IN, 'shatr': SHA_TR, 'shafw': SHA_FW,
       'shadiag': SHA_DIAG, 'n32': N32, 'sesskey': SESSKEY,
       'shamout': SHA(M_OUT), 'shamin': SHA(M_IN)}

COL = {'hold_rs': pk(hold, 'rnd', 'stim'),
       'obs0_4_rs': pk(obs[0:4], 'rnd', 'stim'),
       'obs16_20_rs': pk(obs[16:20], 'rnd', 'stim'),
       'obs0_4_rc': pk(obs[0:4], 'rnd', 'cap'),
       'obs0_4_sc': pk(obs[0:4], 'stim', 'cap'),
       'cal0_4_rk': pk(cal[0:4], 'rnd', 'known'),
       'cal8_12_rk': pk(cal[8:12], 'rnd', 'known'),
       'sha_obs': SHA(pk(obs, 'rnd', 'stim')),
       'sha_cal': SHA(pk(cal, 'rnd', 'known')),
       'sha_hold': SHA(pk(hold, 'rnd', 'stim')),
       'shatr': SHA_TR, 'shadiag': SHA_DIAG, 'mout': M_OUT, 'min': M_IN}
COL = {k: v for k, v in COL.items() if len(v) == 32}

CAP = {'cap': cap0, 'sid': SID, 'hint': hint0, 'mask': MASK16, 'envp': ENVP16,
       'n32lo': N32[:16], 'se0': se[0:16]}

PACKS = {'180_114': struct.pack('<II', 180, 114),
         '199_114': struct.pack('<II', 199, 114)}


def run(shak, s16, m32, col, c16, p8):
    patch = SHA(b'D6PATCH\x00' + N32 + shak + s16 + col)
    g = gatelib.gate(s16, m32, col, c16, bytes(a ^ b for a, b in zip(patch, ARMED)))
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)


def main():
    t0 = time.time()
    tried = 0
    total = len(SHAKEY) * len(S16) * len(M32) * len(COL) * len(CAP) * len(PACKS)
    print('SHAKEY=%d S16=%d M32=%d COL=%d CAP=%d PACK=%d => %d'
          % (len(SHAKEY), len(S16), len(M32), len(COL), len(CAP), len(PACKS), total), flush=True)
    for kn, shak in SHAKEY.items():
        for sn, s16 in S16.items():
            for mn, m32 in M32.items():
                for cn, col in COL.items():
                    for xn, c16 in CAP.items():
                        for pn, p8 in PACKS.items():
                            tried += 1
                            pt = run(shak, s16, m32, col, c16, p8)
                            if pt:
                                print('HIT key=%s state=%s mat=%s col=%s cap=%s pack=%s'
                                      % (kn, sn, mn, cn, xn, pn))
                                print('  pt =', pt)
                                return
                            if tried % 20000 == 0:
                                print('  ..%d/%d %.0fs' % (tried, total, time.time() - t0), flush=True)
    print('tried=%d hits=0 %.0fs' % (tried, time.time() - t0))


main()
