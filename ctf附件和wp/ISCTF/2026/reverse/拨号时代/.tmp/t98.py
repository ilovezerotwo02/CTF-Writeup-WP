"""t98: slot-consistent permutations of gate's 5 args + wider field pools."""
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

ret, out40, _ = t23.run(se, hint, pe)
M = out40[:32]; tail8 = out40[32:40]
trnonce = tr[32:64]; sessnonce = se[16:48]; trdig = se[48:80]
sha_diag = sha(diag); sha_der = sha(der); fwsha = sha(fw); trsha = sha(tr)
K_outer = sha(b'DIAL4-ENVELOPE', b'\x00', M, trnonce, fwsha, trsha)
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')
STATE20 = bytes.fromhex('bab05d89e4bbc18ca204bd616724f8ef')
H6 = bytes.fromhex('0008004167410000040800418870000000080041150100000408004121600000')

env = json.loads('{"session_id":"95a6d606576a711b476000b3024488aa","operation":180,"sequence":114,"contents":"RDZPMQABsE3XPHkeb3MvYNj5br766Qfe1eYPnlFgJrM4dKZZAptIZUy8xtwxBbeyzmfnq2XXGRD3+Hm2qFPr0zF7+A5yP1zX72mNS65vwE38HH+pWFUAmpH/3hl6ubs4acjnEO0NLbtnoIhCqf6u+qfSJVdHihFJye+6nb/sXQuWg8vHXuDCA+STukrLpLaKPx3DxFHwDYB36KiAHsLWJKYf0RdkDINX38ynH36TWO0FRTrwUSTjgtgtdMpfJ2t92zWVNrYvc1UUcQ+d75NFmlHphK1ObW4IpC34FH79/vG68AqGdotK+qI6/1synTzkKjSq1+29ty/Wv4dGy4boGPfc8HqNMIIKnQLRy93NzbS8gDUAtQpYZv1MIsqnqtShJBi1l+BsuBQDpa1/Pe6mTW/7V4nJ4+qQkW2/giUIZO8YQI42NCHAWjo="}')
d6o1 = base64.b64decode(env['contents'])
op, seq = env['operation'], env['sequence']
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
nonce12 = d6o1[6+rsalen:6+rsalen+12]
body = d6o1[6+rsalen+12:]
i = struct.unpack_from('<H', body, 0)[0]
ct = body[2:2+i-16]; tag = body[2+i-16:2+i]
oaep_pt = bytes.fromhex('14a732c614c7ab19803842f0e0071659dccb6c4a9406aa3ef7eef42ae9da8d68')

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

P16 = {'hint': hint, 'state20': STATE20, 'M0': M[:16], 'zero': bytes(16), 'cid': cid,
       'sr32': SRAM[32:48], 'sn0': sessnonce[:16], 'out24': out40[24:40], 'o0': oaep_pt[:16]}
P32 = {'M': M, 'Kout': K_outer, 'sr0': SRAM[:32], 'sr16': SRAM[16:48], 'H6': H6,
       'sha_der': sha_der, 'sesskey': sesskey, 'oaep': oaep_pt, 'fwsha': fwsha,
       'trsha': trsha, 'shaM': sha(M), 'diagpack': b''.join(struct.pack('<II', d[0], d[1]) for d in
       [struct.unpack_from('<IIII', diag, 16+16*k) for k in range(4)])}
NONP = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'Kout': K_outer, 'sr16': SRAM[16:48]}
H5P = {'180_114': struct.pack('<II', op, seq), '114_180': struct.pack('<II', seq, op),
       '199_114': struct.pack('<II', 199, 114)}
# slot layout: s0=16,s1=32,s2=32,s3=16,s4=32 ; roles bad by length:
P16n = list(P16); P32n = list(P32)

t0 = time.time(); tried = hits = 0
for h2n, h2 in P16.items():
  for h4n, h4 in P16.items():
    for non_n, non in NONP.items():
      h8 = sha(b'D6PATCH\x00', non, sha_der, h2, H6)   # patch_context(key,state,R4,nonce)
      base16 = {'h2': h2, 'h4': h4}
      base32 = {}
      for h3n, h3 in P32.items():
        base32['h3_' + h3n] = h3
      base32['h6'] = H6
      base32['h8'] = h8
      # choose which 32B value is h3 (material) and which is h6, which is h8
      for m3 in P32n:
        for s0role in (0, 1):          # s0 gets h2 or h4
          for s3role in (0, 1):
            if s0role == s3role: continue
            for order in ((m3, 'h6', 'h8'), (m3, 'h8', 'h6'), ('h6', m3, 'h8'),
                          ('h6', 'h8', m3), ('h8', m3, 'h6'), ('h8', 'h6', m3)):
              vals32 = []
              okall = True
              for o in order:
                if o == m3: vals32.append(P32[m3])
                elif o == 'h6': vals32.append(H6)
                else: vals32.append(h8)
              p = [h2 if s0role == 0 else h4, vals32[0], vals32[1],
                   h4 if s3role == 1 else h2, vals32[2]]
              if len(p[0]) != 16 or len(p[1]) != 32 or len(p[2]) != 32 or len(p[3]) != 16 or len(p[4]) != 32:
                continue
              g = gate(*p)
              key = sha(b'DIAL6-OUTER\x00', oaep_pt, h2, P32[m3], sha_diag, H6, g, h8)
              for h5n, h5 in H5P.items():
                tried += 1
                if tag_ok(key, b'D6ENV\x00' + h4 + h5 + sha_diag):
                  hits += 1
                  print('HIT', h2n, h4n, non_n, m3, order, s0role, h5n, flush=True)
print('tried', tried, 'hits', hits, '%.1fs' % (time.time()-t0))
