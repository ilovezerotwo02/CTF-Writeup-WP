import struct, hashlib, itertools, zipfile, sys
sys.path.insert(0, '.')
from aesgcm import AES, gcm_decrypt
from gcmtag import tag_of
from gatetest import gate

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin')
der = open('priv.der', 'rb').read()
d6o1 = open('d6o1.bin', 'rb').read()
oaep_pt = open('oaep_pt.bin', 'rb').read()

sha = lambda b: hashlib.sha256(b).digest()
sha_diag = sha(diag)
sha_der = sha(der)

cnt = struct.unpack_from('<I', arch, 8)[0]
off = 12
RECS = []
for i in range(cnt):
    cid = arch[off:off+16]; hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    tr = arch[off+40:off+40+tl]
    se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl
    RECS.append((cid, hint, tr, se, struct.unpack_from('<I', se, 96)[0]))

R = RECS[0]
cid, hint, tr, se, pe = R
sessnonce = se[16:48]
trnonce = tr[32:64]
trsha = sha(tr)
M = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd550')
out40 = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044c700000072000000')

# trace tables
nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(nobs)]
cap_by_round = {r: c for (r, s, p, c) in OBS}

words_by_round = [0x8adf,0xf9f3,0xc9a2,0x50d0,0x67f6,0x6c77,0x66d7,0xa654,
                  0x2d19,0x1042,0xfecc,0x8484,0xfab6,0x6d91,0x6500,0x491a,
                  0x6326,0xaae7,0x0e4a,0xdfe1]
lost = [0x6326,0xaae7,0x0e4a,0xdfe1,0x4e73,0x81f6,0xee20,0x211b]

def le16(ws): return b''.join(struct.pack('<H', w) for w in ws)
def be16(ws): return b''.join(struct.pack('>H', w) for w in ws)
def le32(xs): return b''.join(struct.pack('<I', x) for x in xs)

lost_le = le16(lost)
lost_be = be16(lost)

# hex6 candidates: 32 bytes
h6 = {}
# ASCII-hex of a 16-byte value (collect(collect(x)))
for nm, v16 in [('lost16', lost_le), ('hint', hint), ('cid', cid),
                ('rec16', le16([words_by_round[i] for i in range(16)])),
                ('M0_16', M[:16]), ('M16_32', M[16:32])]:
    h6['asciihex_' + nm] = v16.hex().encode()
# raw 32-byte values
h6['lost_le'] = lost_le
h6['lost_be'] = lost_be
h6['M'] = M
h6['out40_8_40'] = out40[8:40]
h6['trnonce'] = trnonce
h6['sessnonce'] = sessnonce
h6['trsha'] = trsha
h6['fwsha'] = sha(fw)
h6['rec16x2'] = le16([words_by_round[i] for i in range(16)])
h6['cap16'] = le16([cap_by_round[i] for i in range(16)])
h6['blobCap'] = b''.join(struct.pack('<II', r, cap_by_round[r]) for r in range(8))
h6['blobStim'] = b''.join(struct.pack('<II', r, s) for (r, s, p, c) in OBS)[:32]
h6['asciihex_M'] = M.hex().encode()
h6['asciihex_trnonce'] = trnonce.hex().encode()
h6['asciihex_sessnonce'] = sessnonce.hex().encode()

hex5 = struct.pack('<II', 180, 114).hex().encode()

# D6O1
assert d6o1[:4] == b'D6O1'
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
p = 6 + rsalen
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]

ws = {'hint': hint, 'cid': cid, 'lost16': lost_le, 'M0_16': M[:16], 'zero16': bytes(16),
      'tr0_16': tr[:16], 'se0_16': se[:16], 'oaep0_16': oaep_pt[:16]}
c4 = dict(ws)
m3 = {'M': M, 'trnonce': trnonce, 'sessnonce': sessnonce, 'fwsha': sha(fw),
      'trsha': trsha, 'sesha': sha(se[:pe]), 'oaep': oaep_pt, 'sha_diag': sha_diag,
      'asciihex_sessnonce': sessnonce.hex().encode(), 'lost_le': lost_le}
n32 = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'sha_diag': sha_diag,
       'fwsha': sha(fw), 'trsha': trsha}

def patched(state16, h6b, n32b):
    d = hashlib.sha256()
    for x in (b'D6PATCH\x00', n32b, sha_der, state16, h6b):
        d.update(x)
    return d.digest()

for nm, d in (('h6', h6), ('ws', ws), ('c4', c4), ('m3', m3), ('n32', n32)):
    for k, v in d.items():
        if len(v) not in (16, 32):
            print('BADLEN', nm, k, len(v))

tried = 0; hits = 0
for h6n, h6b in h6.items():
    if len(h6b) != 32: continue
    for h2n, h2 in ws.items():
        if len(h2) != 16: continue
        for h4n, h4 in c4.items():
            if len(h4) != 16: continue
            for h3n, h3 in m3.items():
                if len(h3) != 32: continue
                for nn, nv in n32.items():
                    if len(nv) != 32: continue
                    h8 = patched(h2, h6b, nv)
                    g = gate(h2, h3, h6b, h4, h8)
                    key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6b + g + h8)
                    aad = b'D6ENV\x00' + h4 + hex5 + sha_diag
                    tried += 1
                    if tag_of(key, nonce12, ct, aad) == tag:
                        hits += 1
                        print('*** HIT', h6n, h2n, h4n, h3n, nn)
                        print(gcm_decrypt(key, nonce12, ct, tag, aad))
print('tried', tried, 'hits', hits)
