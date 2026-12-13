# -*- coding: utf-8 -*-
"""inner47: 结构化 collect32 候选（按 Lua collect 语义 packing 观测行）+ 窄池组合扫描"""
import sys, os, struct, hashlib, itertools, time
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from gatelib import gate
from aesgcm import gcm_decrypt

A = lambda n: os.path.join(H, 'apk', 'assets', n)
sha = lambda b: hashlib.sha256(b).digest()

d = open(A('backup_session.bin'), 'rb').read()
off = 0xc
cap0 = d[off:off+16]; hint0 = d[off+16:off+32]
tl, sl = struct.unpack_from('<2I', d, off+32)
tr = d[off+40:off+40+tl]; se = d[off+40+tl:off+40+tl+sl]
n32 = tr[32:64]
sha_tr = sha(tr)
sha_diag = sha(open(A('diagnostic_trace.bin'), 'rb').read())
SHA_PRIV = sha(open(os.path.join(H, 'priv.der'), 'rb').read())

ncal, nobs, fit, wbits, coff, ooff, _, _ = struct.unpack_from('<8I', tr, 8)
cal = []
for i in range(ncal):
    r, k, rsv, port, cap, w = struct.unpack_from('<IHHIHH', tr, coff + 16*i)
    cal.append((r, k, rsv, port, cap, w))
obs = []
for i in range(nobs):
    r, s, port, cap, w = struct.unpack_from('<IIIHH', tr, ooff + 16*i)
    obs.append((r, s, port, cap, w))
hold = []
hd = open(A('diagnostic_trace.bin'), 'rb').read()
hc = struct.unpack_from('<I', hd, 8)[0]
for i in range(hc):
    r, s, port, cap, w = struct.unpack_from('<IIIHH', hd, 16 + 16*i)
    hold.append((r, s, port, cap, w))

def pk(rows, a, b):
    return b''.join(struct.pack('<II', x[a], x[b]) for x in rows)

def uniq(seq):
    out = []; seen = set()
    for x in seq:
        if x is None or len(x) != 32 or x in seen: continue
        seen.add(x); out.append(x)
    return out

COLS = []
# 观测/校准/保持 行打包（多种字段组合、多种子集、按 round 排序）
for rows, nm in ((obs, 'obs'), (cal, 'cal'), (hold, 'hold'), (obs+hold, 'obshold')):
    for a, b in ((0, 1), (0, 2), (1, 2)):
        p = pk(rows, a, b)
        for tag, blob in (('raw', p), ('srtr', pk(sorted(rows, key=lambda x: x[0]), a, b))):
            COLS.append((f'{nm}_{a}{b}_{tag}_h', blob[:32]))
            COLS.append((f'{nm}_{a}{b}_{tag}_t', blob[-32:]))
            COLS.append((f'{nm}_{a}{b}_{tag}_sha', sha(blob)))
            COLS.append((f'{nm}_{a}{b}_{tag}_sha_t', sha(blob)[-32:]))
            # 每行取 8 字节但步长为行宽（已含在 blob 里），再来一种：行内数据区
    # 每行整 16 字节拼接后的窗口
    p16 = b''.join(struct.pack('<IHHIHH', *x[:6]) for x in rows) if len(rows[0]) == 6 else b''.join(struct.pack('<IIIHH', *x[:5]) for x in rows)
    if p16:
        COLS.append((f'{nm}_full_h', p16[:32]))
        COLS.append((f'{nm}_full_t', p16[-32:]))
        COLS.append((f'{nm}_full_sha', sha(p16)))

# trace 中采样值区/表区的 8 字节对齐窗口
for base, nm in ((coff, 'coff'), (ooff, 'ooff')):
    for k in range(0, max(0, (len(tr)-base)-32)+1, 4):
        COLS.append((f'{nm}{k}', tr[base+k:base+k+32]))
for k in range(0, len(tr)-32+1, 4):
    COLS.append((f'tr{k}', tr[k:k+32]))
for k in range(0, len(se)-32+1, 4):
    COLS.append((f'se{k}', se[k:k+32]))

COLS = [(n, v) for n, v in COLS if len(v) == 32]
seen = set(); C2 = []
for n, v in COLS:
    if v in seen: continue
    seen.add(v); C2.append((n, v))
COLS = C2

S16 = [('hint0', hint0), ('n32a', n32[:16]), ('n32b', n32[16:]), ('Mh', None)]
M_IN = open(os.path.join(H, 'Minner.bin'), 'rb').read()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
CHAIN = bytes.fromhex('bab05d89e4bbc18ca204bd616724f8ef')
S16 = [('hint0', hint0), ('n32a', n32[:16]), ('n32b', n32[16:]),
       ('Mh', M_OUT[:16]), ('Mt', M_OUT[16:]), ('chh', CHAIN[:16]), ('cht', CHAIN[16:]),
       ('sha_t19', sha_tr[:16]), ('sha_t32', sha_tr[16:32]), ('sd0', sha_diag[:16]), ('sd1', sha_diag[16:]),
       ('cap0', cap0)]
M32 = [('M_OUT', M_OUT), ('M_IN', M_IN), ('SHA_TR', sha_tr), ('SHA_DIAG', sha_diag),
       ('SHA_PRIV', SHA_PRIV), ('n32', n32), ('ch+Mh', CHAIN + M_OUT[:16]),
       ('hint+Mh', hint0 + M_OUT[:16]), ('Mh+n32a', M_OUT[:16] + n32[:16])]
CAPS = [('cap0', cap0), ('lost', tr[64:80]), ('n32a', n32[:16]), ('sha_tr0', sha_tr[:16])]
PACKS = [('180,114', struct.pack('<II', 180, 114)), ('114,180', struct.pack('<II', 114, 180)),
         ('199,114', struct.pack('<II', 199, 114)), ('seqonly', struct.pack('<Q', 114)),
         ('oponly', struct.pack('<Q', 180))]

CT = bytes.fromhex('')  # placeholder

# 内层 D6O1
c = open(os.path.join(H, 'contents0.bin'), 'rb').read()
rsalen = struct.unpack_from('<H', c, 4)[0]
p = 6 + rsalen
NONCE12 = c[p:p+12]
gl = struct.unpack_from('<H', c, p+12)[0]
body = c[p+14:p+14+gl]
CT = body[:len(body)-16]; TG = body[-16:]
print('NONCE12', NONCE12.hex(), 'ct', len(CT), 'tag', TG.hex())
print('cols', len(COLS), 's16', len(S16), 'm32', len(M32), 'caps', len(CAPS), 'packs', len(PACKS))

def try_one(s16, m32, col, c16, p8, a5mode, aadmode=0):
    patch = sha(b'D6PATCH\x00' + n32 + SHA_PRIV + s16 + col)
    a5 = bytes(x ^ y for x, y in zip(patch, bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf'))) if a5mode == 0 else patch
    g = gate(s16, m32, col, c16, a5)
    key = sha(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + sha_diag + col + g + patch)
    if aadmode == 0:
        aad = b'D6ENV\x00' + c16 + p8 + sha_diag
    else:
        aad = b'D6ENV\x00' + p8 + c16 + sha_diag
    return gcm_decrypt(key, NONCE12, CT, TG, aad)

t0 = time.time(); tried = 0; hits = []
for sname, s16 in S16:
    for mname, m32 in M32:
        for cname, col in COLS:
            for cpname, c16 in CAPS:
                for pname, p8 in PACKS:
                    for a5 in (0, 1):
                        tried += 1
                        r = try_one(s16, m32, col, c16, p8, a5)
                        if r is not None:
                            hits.append((sname, mname, cname, cpname, pname, a5, r))
                            print('HIT', sname, mname, cname, cpname, pname, a5, r)
            if tried % 20000 < len(CAPS)*len(PACKS)*2:
                print(f'  ..{tried} {time.time()-t0:.0f}s')
print(f'tried={tried} hits={len(hits)} {time.time()-t0:.0f}s')
