"""内层 D6O1：以「外层已有密钥材料」为根派生 key（不依赖 Host.open 的 6 个未知参数）。

假设：内层信封沿用外层那套已经验证过的材料（M_OUT / trace nonce / 固件摘要 / trace 摘要 /
外层 K / 已解出的外层 JSON），只是换了域分隔串与 AAD。
"""
import hashlib
import struct
import sys
import time

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

from aesgcm import gcm_decrypt

SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
A = r'.tmp\apk'

d = open(A + r'\assets\backup_session.bin', 'rb').read()
tl0, sl0 = struct.unpack_from('<2I', d, 12 + 32)
cap0, hint0 = d[12:28], d[28:44]
tr = d[52:52 + tl0]
se = d[52 + tl0:52 + tl0 + sl0]
NONCE32 = tr[32:64]
DIAG = open(A + r'\assets\diagnostic_trace.bin', 'rb').read()
FW = open(A + r'\assets\dsp_handler.bin', 'rb').read()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()
SID = bytes.fromhex('95a6d606576a711b476000b3024488aa')

env = open('.tmp/contents0.bin', 'rb').read()
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
NONCE12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
CT, TG = body[:-16], body[-16:]
RSA_CT = env[6:6 + rl]
ENV_HEAD = b'D6O1' + struct.pack('<H', rl)
OUTER_JSON = open('.tmp/outer.json', 'rb').read() if __import__('os').path.exists('.tmp/outer.json') else b''

K_OUT = SHA(b'DIAL4-ENVELOPE\x00' + M_OUT + NONCE32 + SHA(FW) + SHA(tr))
SHA_TR, SHA_FW, SHA_DIAG = SHA(tr), SHA(FW), SHA(DIAG)
PACK = struct.pack('<II', 180, 114)

# ---- 根材料 ----
ROOTS = {
    'M_OUT': M_OUT,
    'M_IN': M_IN,
    'K_OUT': K_OUT,
    'sha_MOUT': SHA(M_OUT),
    'sha_MIN': SHA(M_IN),
    'sha_KOUT': SHA(K_OUT),
    'NONCE32': NONCE32,
    'sha_tr': SHA_TR,
    'sha_fw': SHA_FW,
    'sha_diag': SHA_DIAG,
    'hint': hint0 + hint0,
    'cap': cap0 + cap0,
}

DOMS = [b'DIAL6-OUTER\x00', b'DIAL4-ENVELOPE\x00', b'DIAL6-INNER\x00',
        b'DIAL4-INNER\x00', b'D6O1', b'D6ENV\x00', b'D6SEAL\x00', b'D6CODE',
        b'DIAL6-SEAL\x00', b'', b'BS2-SEAL\x00']

TAILS = {
    'none': b'',
    'sid': SID,
    'cap': cap0,
    'nonce12': NONCE12,
    'n32lo': NONCE32[:16],
    'n32hi': NONCE32[16:],
    'pack': PACK,
    'rct': RSA_CT,
    'head': ENV_HEAD,
    'sha_tr': SHA_TR,
    'sha_diag': SHA_DIAG,
    'sha_fw': SHA_FW,
}

AADS = {
    'empty': b'',
    'D6ENV': b'D6ENV\x00',
    'D6ENV+cap+pack+sha': b'D6ENV\x00' + cap0 + PACK + SHA_DIAG,
    'D6ENV+sid+pack+sha': b'D6ENV\x00' + SID + PACK + SHA_DIAG,
    'D6ENV+cap+zero8+sha': b'D6ENV\x00' + cap0 + bytes(8) + SHA_DIAG,
    'D6O1': b'D6O1',
    'head18': ENV_HEAD,
    'sha_se+sha_tr+head18': SHA(se[:399]) + SHA_TR + ENV_HEAD,
    'nonce12': NONCE12,
    'sid': SID,
    'cap': cap0,
    'pack': PACK,
    'sha_diag': SHA_DIAG,
    'D6ENV+head': b'D6ENV\x00' + ENV_HEAD,
    'D6ENV+rct': b'D6ENV\x00' + RSA_CT,
}

if __name__ == '__main__':
    t0 = time.time()
    tried = hits = 0
    # 1) 直接根当 key
    for rn, rk in ROOTS.items():
        for an, aad in AADS.items():
            tried += 1
            pt = gcm_decrypt(rk, NONCE12, CT, TG, aad)
            if pt is not None:
                hits += 1
                print('HIT direct root=%s aad=%s -> %r' % (rn, an, pt))
    # 2) dom | root | tail 的 sha
    for dom in DOMS:
        for rn, rk in ROOTS.items():
            for tn, tl in TAILS.items():
                k = SHA(dom + rk + tl)
                for an in ('empty', 'D6ENV', 'D6ENV+cap+pack+sha', 'head18', 'D6O1'):
                    tried += 1
                    pt = gcm_decrypt(k, NONCE12, CT, TG, AADS[an])
                    if pt is not None:
                        hits += 1
                        print('HIT sha(dom=%r root=%s tail=%s) aad=%s -> %r'
                              % (dom, rn, tn, an, pt))
                # 3) dom | tail | root
                k = SHA(dom + tl + rk)
                for an in ('empty', 'D6ENV', 'D6ENV+cap+pack+sha'):
                    tried += 1
                    pt = gcm_decrypt(k, NONCE12, CT, TG, AADS[an])
                    if pt is not None:
                        hits += 1
                        print('HIT sha(dom=%r tail=%s root=%s) aad=%s -> %r'
                              % (dom, tn, rn, an, pt))
        if hits:
            break
    print('tried=%d hits=%d  %.1fs' % (tried, hits, time.time() - t0))
