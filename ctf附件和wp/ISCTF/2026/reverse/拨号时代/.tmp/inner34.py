"""内层 D6O1 大扫：锁定 material32=M_OUT / capture16=cap0 / pack8，扫 state16 × collect32。

Host.open 逐字公式：
  gate  = Bridge.gate(hex2, hex3, hex6, hex4, hex8)      # 长度 16/32/32/16/32
  hex8  = patchCtx = sha(b"D6PATCH\\0" + nonce32 + sha(priv) + hex2 + hex6)
  key   = sha(b"DIAL6-OUTER\\0" + M_inner + hex2 + hex3 + sha(diag) + hex6 + gate + hex8)
  AAD   = b"D6ENV\\0" + hex4 + hex5 + sha(diag)
入口 hex2=state16  hex3=material32  hex4=capture16  hex5=pack8  hex6=collect32  hex8=patchCtx
armed 时 gate 的第 5 参先 XOR ARMED。
"""
import hashlib
import struct
import sys
import time
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import gatelib
import model93
from aesgcm import gcm_decrypt
from chain_all import parse_trace

SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
ARMED = bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
A = r'.tmp\apk'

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
FW = open(A + r'\assets\dsp_handler.bin', 'rb').read()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open('.tmp/Minner.bin', 'rb').read()
BLOB = open('.tmp/legacy_blob.bin', 'rb').read()
CONT = open('.tmp/contents0.bin', 'rb').read()
D6SE1 = zipfile.ZipFile(A + r'\assets\pool.snapshot').read('envelope.d6o1')
SIG = open(A + r'\assets\classes.sig', 'rb').read()

env = CONT
rl = struct.unpack_from('<H', env, 4)[0]
pp = 6 + rl
NONCE12 = env[pp:pp + 12]
gl = struct.unpack_from('<H', env, pp + 12)[0]
body = env[pp + 14:pp + 14 + gl]
CT, TG = body[:-16], body[-16:]

obs = sorted(t['obs'], key=lambda x: x['rnd'])
cal = sorted(t['cals'], key=lambda x: x['rnd'])
st = list(struct.unpack('<4I', hint0))
for x in obs:
    _, st = model93.samp93(x['rnd'], x['stim'], st)
CHAIN16 = struct.pack('<4I', *st)

# ---------------- state16 池 ----------------
S16 = {}
S16['hint'] = hint0
S16['chain'] = CHAIN16
S16['cap'] = cap0
S16['Mout0'] = M_OUT[:16]
S16['Min0'] = M_IN[:16]
S16['nonce0'] = NONCE32[:16]
S16['nonce1'] = NONCE32[16:32]
S16['sha_tr0'] = SHA(trace0)[:16]
S16['tr32'] = trace0[32:48]
S16['se16'] = sess0[16:32]
for i in range(0, len(trace0) - 15, 16):
    S16['tr@%03d' % i] = trace0[i:i + 16]
for i in range(0, len(sess0) - 15, 16):
    S16['se@%03d' % i] = sess0[i:i + 16]
S16 = {k: v for k, v in S16.items() if len(v) == 16}

# ---------------- collect32 池 ----------------
COL = {}


def pk(rows, k2):
    return b''.join(struct.pack('<II', r['rnd'], r[k2]) for r in rows)


for nm, rows in (('obs', obs), ('cal', cal), ('mrg', sorted(obs + cal, key=lambda x: x['rnd']))):
    for fld in ('stim', 'known', 'cap', 'port'):
        try:
            full = pk(rows, fld)
        except KeyError:
            continue
        for i in range(len(rows) - 3):
            COL['%s_%s_%02d' % (nm, fld, i)] = full[8 * i:8 * i + 32]
# 反向 (stim, round)
for nm, rows in (('obs', obs), ('cal', cal)):
    try:
        f = b''.join(struct.pack('<II', r['stim'], r['rnd']) for r in rows)
    except KeyError:
        continue
    for i in range(len(rows) - 3):
        COL['%s_rev_%02d' % (nm, i)] = f[8 * i:8 * i + 32]

WIN = {'sess': (sess0, 1), 'trace': (trace0, 1), 'diag': (DIAG, 1), 'blob': (BLOB, 1),
       'cont': (CONT, 1), 'd6se1': (D6SE1, 1), 'fw': (FW, 4), 'bsess': (d, 1)}
for nm, (buf, st_) in WIN.items():
    for i in range(0, max(1, len(buf) - 31), st_):
        COL['%s@%d' % (nm, i)] = buf[i:i + 32]

for nm, buf in (('tr', trace0), ('se', sess0), ('diag', DIAG), ('blob', BLOB),
                ('d6se1', D6SE1), ('Mout', M_OUT), ('Min', M_IN), ('col_all', b'')):
    COL['sha_' + nm] = SHA(buf)
COL['sha_tr_se'] = SHA(trace0 + sess0)
COL['sha_se_tr'] = SHA(sess0 + trace0)
COL['sha_tr_n'] = SHA(trace0 + NONCE32)
COL['sha_n_tr'] = SHA(NONCE32 + trace0)
COL['sha_obs_all'] = SHA(pk(obs, 'stim'))
COL['sha_cal_all'] = SHA(pk(cal, 'known'))
COL['sha_obs_n'] = SHA(pk(obs, 'stim') + NONCE32)
COL['sha_cal_n'] = SHA(pk(cal, 'known') + NONCE32)
COL['Mout'] = M_OUT
COL['Min'] = M_IN
COL['zeros'] = bytes(32)
COL['sig1'] = SIG + bytes(32 - len(SIG)) if len(SIG) < 32 else SIG[:32]
COL = {k: v for k, v in COL.items() if len(v) == 32}
print('state16=%d collect32=%d' % (len(S16), len(COL)))


def attempt(s16, m32, col, c16, p8, a5mode):
    patch = SHA(b'D6PATCH\x00' + NONCE32 + SHA_PRIV + s16 + col)
    if a5mode == 0:
        a5 = bytes(x ^ y for x, y in zip(patch, ARMED))
    elif a5mode == 1:
        a5 = patch
    else:
        a5 = bytes(x ^ y for x, y in zip(patch, col))
    g = gatelib.gate(s16, m32, col, c16, a5)
    key = SHA(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch)
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)


def main():
    t0 = time.time()
    tried = hits = 0
    packs = [('180_114', struct.pack('<II', 180, 114)),
             ('199_114', struct.pack('<II', 199, 114))]
    for pn, p8 in packs:
        for sn, s16 in S16.items():
            for cn, col in COL.items():
                if col == s16[:32] or col == s16:
                    pass
                for a5m in (0,):
                    tried += 1
                    pt = attempt(s16, M_OUT, col, cap0, p8, a5m)
                    if pt is not None:
                        hits += 1
                        print('HIT pack=%s state=%s collect=%s a5=%d' % (pn, sn, cn, a5m))
                        print('    pt =', pt)
                        print('    pt.hex =', pt.hex())
                if tried % 20000 == 0:
                    print('  ... tried=%d  %.0fs' % (tried, time.time() - t0), flush=True)
    print('tried=%d hits=%d  %.0fs' % (tried, hits, time.time() - t0))


if __name__ == '__main__':
    main()
