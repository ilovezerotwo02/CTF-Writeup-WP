import struct, hashlib, zipfile, sys
sys.path.insert(0, '.')
import t23
from aesgcm import gcm_decrypt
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
R = None
for i in range(cnt):
    cid = arch[off:off+16]; hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    tr = arch[off+40:off+40+tl]; se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl
    if i == 0:
        R = (cid, hint, tr, se, struct.unpack_from('<I', se, 96)[0])
cid, hint, tr, se, pe = R
ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28
M = out40[:32]
print('M     =', M.hex())
print('tail8 =', out40[32:].hex())
sessnonce = se[16:48]
trnonce = tr[32:64]

nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(nobs)]
CAP = {r: c for (r, s, p, c) in OBS}
STIM = {r: s for (r, s, p, c) in OBS}

# diag trace
assert diag[:8] == b'D5HOLD\x00\x00'
nd = struct.unpack_from('<I', diag, 8)[0]
sr = struct.unpack_from('<I', diag, 12)[0]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16*i) for i in range(nd)]
print('diag', nd, sr, DOBS)

def pk(seq, key):
    return b''.join(struct.pack('<II', a, b) for (a, b) in seq)

X = {}
X['diag_stim'] = pk([(r, s) for (r, s, p, c) in DOBS], 0)
X['diag_cap'] = pk([(r, c) for (r, s, p, c) in DOBS], 0)
X['arch_stim_r0_3'] = pk([(r, STIM[r]) for r in range(4)], 0)
X['arch_cap_r0_3'] = pk([(r, CAP[r]) for r in range(4)], 0)
X['arch_stim_phys4'] = pk([(s, p) for (r, s, p, c) in OBS[:4]], 0)
X['arch_cap_phys4'] = pk([(r, c) for (r, s, p, c) in OBS[:4]], 0)
X['arch_stim16_19'] = pk([(r, STIM[r]) for r in range(16, 20)], 0)
X['arch_cap16_19'] = pk([(r, CAP[r]) for r in range(16, 20)], 0)
X['M'] = M
X['sessnonce'] = sessnonce
X['trnonce'] = trnonce
X['trsha'] = sha(tr)
X['fwsha'] = sha(fw)
X['sha_diag'] = sha_diag
X['cid2'] = cid * 2
X['hint2'] = hint * 2
X['out40_0_32'] = out40[:32]
X['out40_8_40'] = out40[8:40]
lost = [0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b]
X['lost_le4'] = b''.join(struct.pack('<Q', 0))[:32]
X['lost32'] = b''.join(struct.pack('<H', w) for w in lost) + b''.join(struct.pack('<H', w) for w in lost)
X['zero32'] = bytes(32)
X['cap_round_le'] = b''.join(struct.pack('<H', CAP[r]) for r in range(16))
X['cap_round_le'] = X['cap_round_le'] + b''.join(struct.pack('<H', CAP[r]) for r in range(16, 32) if r in CAP)

hex5 = struct.pack('<II', 180, 114).hex().encode()

assert d6o1[:4] == b'D6O1'
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
p = 6 + rsalen
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]

h2 = hint
h3 = M
h4 = cid
tried = hits = 0
for xn, xb in X.items():
    if len(xb) != 32:
        print('skip', xn, len(xb)); continue
    h6 = xb.hex().encode()
    for nonce_choice, nb in (('sess', sessnonce), ('tr', trnonce)):
        h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + xb)
        g = gate(h2, h3, h6, h4, h8)
        key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
        aad = b'D6ENV\x00' + h4 + hex5 + sha_diag
        tried += 1
        if tag_of(key, nonce12, ct, aad) == tag:
            hits += 1
            print('*** HIT', xn, nonce_choice)
            print(gcm_decrypt(key, nonce12, ct, tag, aad))
print('tried', tried, 'hits', hits)
