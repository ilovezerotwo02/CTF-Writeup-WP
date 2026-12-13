"""t102: final focused sweep. gate's 5th buffer XOR ARM when armed; hex8 = patchContext output."""
import sys, struct, hashlib, zipfile, json, base64, time
sys.path.insert(0, '.')
import t23
from aesgcm import AES
from gatetest import gate

apk = zipfile.ZipFile('../拨号时代.apk')
arch = apk.read('assets/backup_session.bin'); diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin'); dex = apk.read('classes.dex')
so = apk.read('lib/arm64-v8a/libdial.so')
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
ret, out40, _ = t23.run(se, hint, pe)
M = out40[:32]
trnonce = tr[32:64]; sessnonce = se[16:48]; trdig = se[48:80]
sha_diag = sha(diag); sha_der = sha(der); fwsha = sha(fw); trsha = sha(tr)
K_outer = sha(b'DIAL4-ENVELOPE', b'\x00', M, trnonce, fwsha, trsha)
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')
STATE20 = bytes.fromhex('bab05d89e4bbc18ca204bd616724f8ef')
H6 = bytes.fromhex('0008004167410000040800418870000000080041150100000408004121600000')
ARM = gate(bytes(16), bytes(32), bytes(32), bytes(16), bytes(32))

env = json.loads('{"operation":180,"sequence":114,"contents":"RDZPMQABsE3XPHkeb3MvYNj5br766Qfe1eYPnlFgJrM4dKZZAptIZUy8xtwxBbeyzmfnq2XXGRD3+Hm2qFPr0zF7+A5yP1zX72mNS65vwE38HH+pWFUAmpH/3hl6ubs4acjnEO0NLbtnoIhCqf6u+qfSJVdHihFJye+6nb/sXQuWg8vHXuDCA+STukrLpLaKPx3DxFHwDYB36KiAHsLWJKYf0RdkDINX38ynH36TWO0FRTrwUSTjgtgtdMpfJ2t92zWVNrYvc1UUcQ+d75NFmlHphK1ObW4IpC34FH79/vG68AqGdotK+qI6/1synTzkKjSq1+29ty/Wv4dGy4boGPfc8HqNMIIKnQLRy93NzbS8gDUAtQpYZv1MIsqnqtShJBi1l+BsuBQDpa1/Pe6mTW/7V4nJ4+qQkW2/giUIZO8YQI42NCHAWjo="}')
d6o1 = base64.b64decode(env['contents']); op, seq = env['operation'], env['sequence']
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
nonce12 = d6o1[6+rsalen:6+rsalen+12]; body = d6o1[6+rsalen+12:]
i = struct.unpack_from('<H', body, 0)[0]
ct = body[2:2+i-16]; tag = body[2+i-16:2+i]
oaep_pt = open('oaep_pt.bin', 'rb').read()

R_ = 0xE1 << 120
def gmul(x, y):
    z = 0; v = y
    for k in range(127, -1, -1):
        if (x >> k) & 1: z ^= v
        v = (v >> 1) ^ R_ if v & 1 else v >> 1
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

ST16 = {'hint': hint, 'state20': STATE20, 'cid': cid, 'M0': M[:16], 'zero': bytes(16),
        'sr32': SRAM[32:48], 'sn0': sessnonce[:16], 'o0': oaep_pt[:16], 'out24': out40[24:40],
        'tr64': tr[64:80], 'diag0': diag[0:16], 'se112': se[112:128]}
CP16 = {'sr32': SRAM[32:48], 'cid': cid, 'hint': hint, 'zero': bytes(16), 'M0': M[:16],
        'tr64': tr[64:80], 'se112': se[112:128], 'diag64': diag[64:80], 'o0': oaep_pt[:16],
        'sn0': sessnonce[:16], 'out24': out40[24:40], 'state20': STATE20}
MT32 = {'M': M, 'Kout': K_outer, 'sr0': SRAM[:32], 'sr16': SRAM[16:48], 'H6': H6,
        'sha_der': sha_der, 'sesskey': sesskey, 'oaep': oaep_pt, 'fwsha': fwsha,
        'trsha': trsha, 'trdig': trdig, 'shaM': sha(M), 'ARM': ARM, 'diagpack': diag[16:80]}
NON32 = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'Kout': K_outer,
         'sr16': SRAM[16:48], 'trdig': trdig, 'oaep': oaep_pt, 'sesskey': sesskey}
H5 = {'180_114': struct.pack('<II', op, seq), '114_180': struct.pack('<II', seq, op)}

t0 = time.time(); tried = hits = 0
for s_n, s in ST16.items():
    for c_n, c in CP16.items():
        for m_n, m in MT32.items():
            if len(m) != 32:
                continue
            for k_n, non in NON32.items():
                if len(non) != 32:
                    continue
                h8 = sha(b'D6PATCH\x00', non, sha_der, s, H6)
                for arm_on in (True, False):
                    e = bytes(x ^ y for x, y in zip(h8, ARM)) if arm_on else h8
                    if not arm_on and e != bytes(32):
                        continue  # unarmed path demands all-zero 5th arg
                    g = gate(s, m, H6, c, e)
                    key = sha(b'DIAL6-OUTER\x00', oaep_pt, s, m, sha_diag, H6, g, h8)
                    for h5n, h5 in H5.items():
                        tried += 1
                        if tag_ok(key, b'D6ENV\x00' + c + h5 + sha_diag):
                            hits += 1
                            print('HIT', s_n, c_n, m_n, k_n, 'arm' if arm_on else 'noarm', h5n, flush=True)
print('tried', tried, 'hits', hits, '%.1fs' % (time.time()-t0))
