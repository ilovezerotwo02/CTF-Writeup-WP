import struct, hashlib, itertools, zipfile, io, sys
sys.path.insert(0, '.')
from aesgcm import AES
from gcmtag import tag_of
from gatetest import gate

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin')
pcap = open(D + 'backup_transfer.pcap', 'rb').read()
der = open('priv.der', 'rb').read()
d6o1 = open('d6o1.bin', 'rb').read()
oaep_pt = open('oaep_pt.bin', 'rb').read()

sha = lambda b: hashlib.sha256(b).digest()
sha_diag = sha(diag)
sha_der = sha(der)

# parse archive
assert arch[:8] == b'D5ARCH\x00\x00'
cnt = struct.unpack_from('<I', arch, 8)[0]
off = 12
RECS = []
for i in range(cnt):
    cid = arch[off:off+16]; hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    tr = arch[off+40:off+40+tl]
    se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl
    RECS.append(dict(cid=cid, hint=hint, tr=tr, se=se,
                     pe=struct.unpack_from('<I', se, 96)[0]))

R = RECS[0]
se, tr, pe = R['se'], R['tr'], R['pe']
cid, hint = R['cid'], R['hint']
sessnonce = se[16:48]
trnonce = tr[32:64]
trsha = sha(tr)
sesha = sha(se[:pe])
fwsha = sha(fw)
M = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd550')
out40 = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044c700000072000000')

# observed u16 per round (rec0) recovered earlier
words_by_round = [0x8adf,0xf9f3,0xc9a2,0x50d0,0x67f6,0x6c77,0x66d7,0xa654,
                  0x2d19,0x1042,0xfecc,0x8484,0xfab6,0x6d91,0x6500,0x491a,
                  0x6326,0xaae7,0x0e4a,0xdfe1]
lost = [0x6326,0xaae7,0x0e4a,0xdfe1,0x4e73,0x81f6,0xee20,0x211b]
lost_le = b''.join(struct.pack('<H', w) for w in lost)

# observed stimulus/round/captured from trace
nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = []
for i in range(nobs):
    rnd, stim, port, cap = struct.unpack_from('<IIIH', tr, obsoff + 16*i)
    OBS.append((rnd, stim, port, cap))

# recovered u16 (recovered from captured via enc inverse) keyed by round
rec_by_round = {}
for (rnd, stim, port, cap) in OBS:
    rec_by_round[rnd] = words_by_round[rnd]

def w16(words, endian='<'):
    return b''.join(struct.pack(endian + 'H', w) for w in words)

# hex6 candidates: 32 bytes
hex6_cands = {}
hex6_cands['rec_r0_15_le'] = w16([rec_by_round[i] for i in range(16)], '<')
hex6_cands['rec_r0_15_be'] = w16([rec_by_round[i] for i in range(16)], '>')
hex6_cands['rec_r16_19_le'] = w16([rec_by_round[i] for i in range(16,20)], '<')
hex6_cands['lost_le'] = lost_le
hex6_cands['lost_be'] = w16(lost, '>')
# captured values by round
cap_by_round = {rnd: cap for (rnd, stim, port, cap) in OBS}
hex6_cands['cap_r0_15_le'] = w16([cap_by_round[i] for i in range(16)], '<')
hex6_cands['cap_r0_15_be'] = w16([cap_by_round[i] for i in range(16)], '>')
# pack(round,stim) stream, first 32 bytes in sorted-round order
blob = b''.join(struct.pack('<II', r, cap_by_round[r]) for r in range(20))
hex6_cands['blob_round_cap'] = blob[:32]
blob2 = b''.join(struct.pack('<II', r, s) for (r, s, p, c) in OBS)
hex6_cands['blob_phys'] = blob2[:32]
hex6_cands['M'] = M

hex2_cands = {'hint': hint, 'cid': cid, 'lost16': lost_le, 'tr0_16': tr[:16],
              'M0_16': M[:16], 'se0_16': se[:16], 'oaep0_16': oaep_pt[:16],
              'zero': bytes(16), 'trsha0_16': trsha[:16]}
hex4_cands = {'cid': cid, 'hint': hint, 'lost16': lost_le, 'M0_16': M[:16],
              'se0_16': se[:16], 'tr0_16': tr[:16], 'zero': bytes(16)}
hex3_cands = {'M': M, 'trnonce': trnonce, 'sessnonce': sessnonce, 'fwsha': fwsha,
              'trsha': trsha, 'sesha': sesha, 'oaep': oaep_pt, 'sha_diag': sha_diag}
nonce32_cands = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'sha_diag': sha_diag}

hex5 = struct.pack('<II', 180, 114).hex().encode()

# inner D6O1
assert d6o1[:4] == b'D6O1'
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
p = 6 + rsalen
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]
print('nonce12', nonce12.hex(), 'ct', len(ct), 'tag', tag.hex())

def patch_context(key_hex_str, state16, hex6bytes, nonce32):
    d = hashlib.sha256()
    for x in (b'D6PATCH\x00', nonce32, sha_der, state16, hex6bytes):
        d.update(x)
    return d.digest()

hits = 0
tried = 0
for h6n, h6 in hex6_cands.items():
    if len(h6) != 32: continue
    for h2n, h2 in hex2_cands.items():
        for h4n, h4 in hex4_cands.items():
            for h3n, h3 in hex3_cands.items():
                for n32n, n32 in nonce32_cands.items():
                    h8 = patch_context(None, h2, h6, n32)
                    g = gate(h2, h3, h6, h4, h8)
                    key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
                    aad = b'D6ENV\x00' + h4 + hex5 + sha_diag
                    tried += 1
                    if tag_of(key, nonce12, ct, aad) == tag:
                        hits += 1
                        print('*** HIT', h6n, h2n, h4n, h3n, n32n)
                        from aesgcm import gcm_decrypt
                        print(gcm_decrypt(key, nonce12, ct, tag, aad))
print('tried', tried, 'hits', hits)
