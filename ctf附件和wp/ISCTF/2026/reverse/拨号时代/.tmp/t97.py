"""t97: test all 120 permutations of gate's 5 arguments (register mapping uncertainty),
and a few AAD orderings, over the most plausible field values."""
import sys, struct, hashlib, zipfile, json, base64, itertools, time
sys.path.insert(0, '.')
import t23
from aesgcm import AES
from gatetest import gate

apk = zipfile.ZipFile('../拨号时代.apk')
arch = apk.read('assets/backup_session.bin'); diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin')
zp = zipfile.ZipFile('apk/assets/pool.snapshot')
sesskey = bytes.fromhex(zp.read('session.key').strip().decode())
der = open('priv.der', 'rb').read()
sha = lambda *a: hashlib.sha256(b''.join(a)).digest()

n = struct.unpack_from('<I', arch, 8)[0]; off = 12; RECS = []
for _ in range(n):
    cid = arch[off:off+16]; hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    tr = arch[off+40:off+40+tl]; se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl; RECS.append((cid, hint, tr, se))
cid, hint, tr, se = RECS[0]
pe = struct.unpack_from('<I', se, 96)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(20)]
DOBS = [struct.unpack_from('<IIII', diag, 16 + 16*i) for i in range(4)]
ret, out40, _ = t23.run(se, hint, pe)
M = out40[:32]
trnonce = tr[32:64]; sessnonce = se[16:48]; trdig = se[48:80]
sha_diag = sha(diag); sha_der = sha(der); fwsha = sha(fw); trsha = sha(tr)
K_outer = sha(b'DIAL4-ENVELOPE', b'\x00', M, trnonce, fwsha, trsha)
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')
d6o1 = base64.b64decode(json.loads('{"session_id":"95a6d606576a711b476000b3024488aa","operation":180,"sequence":114,"contents":"RDZPMQABsE3XPHkeb3MvYNj5br766Qfe1eYPnlFgJrM4dKZZAptIZUy8xtwxBbeyzmfnq2XXGRD3+Hm2qFPr0zF7+A5yP1zX72mNS65vwE38HH+pWFUAmpH/3hl6ubs4acjnEO0NLbtnoIhCqf6u+qfSJVdHihFJye+6nb/sXQuWg8vHXuDCA+STukrLpLaKPx3DxFHwDYB36KiAHsLWJKYf0RdkDINX38ynH36TWO0FRTrwUSTjgtgtdMpfJ2t92zWVNrYvc1UUcQ+d75NFmlHphK1ObW4IpC34FH79/vG68AqGdotK+qI6/1synTzkKjSq1+29ty/Wv4dGy4boGPfc8HqNMIIKnQLRy93NzbS8gDUAtQpYZv1MIsqnqtShJBi1l+BsuBQDpa1/Pe6mTW/7V4nJ4+qQkW2/giUIZO8YQI42NCHAWjo="}')['contents'])
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
nonce12 = d6o1[6+rsalen:6+rsalen+12]
body = d6o1[6+rsalen+12:]
i = struct.unpack_from('<H', body, 0)[0]
ct = body[2:2+i-16]; tag = body[2+i-16:2+i]
oaep_pt = bytes.fromhex('14a732c614c7ab19803842f0e0071659dccb6c4a9406aa3ef7eef42ae9da8d68')
H6 = bytes.fromhex('0008004167410000040800418870000000080041150100000408004121600000')
ARM = gate(bytes(16), bytes(32), bytes(32), bytes(16), bytes(32))

R = 0xE1 << 120
def gmul(x, y):
    z = 0; v = y
    for k in range(127, -1, -1):
        if (x >> k) & 1: z ^= v
        v = (v >> 1) ^ R if v & 1 else v >> 1
    return z
def blocks(b):
    b = b + b'\x00' * ((-len(b)) % 16)
    return [int.from_bytes(b[k:k+16], 'big') for k in range(0, len(b), 16)]
def tag_ok(key, aad):
    a = AES(key)
    h = int.from_bytes(a.encrypt_block(bytes(16)), 'big')
    y = 0
    for blk in blocks(aad) + blocks(ct):
        y = gmul(y ^ blk, h)
    y = gmul(y ^ (((len(aad)*8) << 64) | (len(ct)*8)), h)
    ek = int.from_bytes(a.encrypt_block(nonce12 + b'\x00\x00\x00\x01'), 'big')
    return (y ^ ek).to_bytes(16, 'big') == tag

H2P = {'hint': hint, 'zero': bytes(16), 'cid': cid, 'M0': M[:16], 'sr32': SRAM[32:48],
       'sn0': sessnonce[:16], 'armx': bytes(x ^ y for x, y in zip(ARM[:16], ARM[16:])),
       'd24lo': struct.pack('<II', DOBS[0][0], DOBS[0][1])[:16]}
H3P = {'M': M, 'Kout': K_outer, 'sha_der': sha_der, 'sesskey': sesskey, 'sr0': SRAM[:32],
       'sr16': SRAM[16:48], 'zero': bytes(32), 'oaep': oaep_pt, 'fwsha': fwsha,
       'trsha': trsha, 'sha_diag': sha_diag, 'ARM': ARM, 'shaM': sha(M)}
H4P = {'cid': cid, 'hint': hint, 'zero': bytes(16), 'sr32': SRAM[32:48], 'M0': M[:16],
       'sn0': sessnonce[:16], 'o0': oaep_pt[:16], 'armx': bytes(x ^ y for x, y in zip(ARM[:16], ARM[16:]))}
NONP = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'trdig': trdig, 'Kout': K_outer}
H5P = {'p180_114': struct.pack('<II', 180, 114), 'p199_114': struct.pack('<II', 199, 114)}
PERMS = list(itertools.permutations(range(5)))

t0 = time.time(); tried = hits = 0
for h2n, h2 in H2P.items():
    for h3n, h3 in H3P.items():
        for h4n, h4 in H4P.items():
            for non_n, non in NONP.items():
                h8 = sha(b'D6PATCH\x00', non, sha_der, h2, H6)
                base = [h2, h3, H6, h4, h8]
                for pm in PERMS:
                    g = gate(*[base[k] for k in pm])
                    key = sha(b'DIAL6-OUTER\x00', oaep_pt, h2, h3, sha_diag, H6, g, h8)
                    for h5n, h5 in H5P.items():
                        tried += 1
                        if tag_ok(key, b'D6ENV\x00' + h4 + h5 + sha_diag):
                            hits += 1
                            print('HIT', h2n, h3n, h4n, non_n, h5n, 'perm', pm, flush=True)
print('tried', tried, 'hits', hits, '%.1fs' % (time.time()-t0))
