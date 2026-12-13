"""Stage search: separate hex2/hex3/hex4/hex5/hex6/hex8 pools, h8 may be independent."""
import sys, struct, hashlib, zipfile, json, base64, time
sys.path.insert(0, '.')
import t23
from aesgcm import AES
from gatetest import gate

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin'); diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin'); so = apk.read('lib/arm64-v8a/libdial.so')
dex = apk.read('classes.dex'); csig = apk.read('assets/classes.sig')
zp = zipfile.ZipFile('apk/assets/pool.snapshot')
sesskey_txt = zp.read('session.key').strip()
der = open('priv.der', 'rb').read()
M32 = 0xffffffff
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
assert ret == 0x28
M = out40[:32]
trnonce = tr[32:64]; sessnonce = se[16:48]
sha_diag = sha(diag); sha_der = sha(der); fwsha = sha(fw); trsha = sha(tr); sosha = sha(so)
K_outer = sha(b'DIAL4-ENVELOPE', b'\x00', M, trnonce, fwsha, trsha)
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')
ptail = bytes.fromhex('f5d0530466d7a88cd38408452eee7e1ddfd16d9470ed820d4b69dd4ba682b3b4')
sesskey = bytes.fromhex(sesskey_txt.decode())
ENV_JSON = open('env_plain.json', 'rb').read() if False else None
EJ = '{"session_id":"95a6d606576a711b476000b3024488aa","operation":180,"sequence":114,"contents":"RDZPMQABsE3XPHkeb3MvYNj5br766Qfe1eYPnlFgJrM4dKZZAptIZUy8xtwxBbeyzmfnq2XXGRD3+Hm2qFPr0zF7+A5yP1zX72mNS65vwE38HH+pWFUAmpH/3hl6ubs4acjnEO0NLbtnoIhCqf6u+qfSJVdHihFJye+6nb/sXQuWg8vHXuDCA+STukrLpLaKPx3DxFHwDYB36KiAHsLWJKYf0RdkDINX38ynH36TWO0FRTrwUSTjgtgtdMpfJ2t92zWVNrYvc1UUcQ+d75NFmlHphK1ObW4IpC34FH79/vG68AqGdotK+qI6/1synTzkKjSq1+29ty/Wv4dGy4boGPfc8HqNMIIKnQLRy93NzbS8gDUAtQpYZv1MIsqnqtShJBi1l+BsuBQDpa1/Pe6mTW/7V4nJ4+qQkW2/giUIZO8YQI42NCHAWjo="}'
d6o1 = base64.b64decode(json.loads(EJ)['contents'])
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
nonce12 = d6o1[6+rsalen:6+rsalen+12]
body = d6o1[6+rsalen+12:]
i = struct.unpack_from('<H', body, 0)[0]
ct = body[2:2+i-16]; tag = body[2+i-16:2+i]
oaep_pt = bytes.fromhex('14a732c614c7ab19803842f0e0071659dccb6c4a9406aa3ef7eef42ae9da8d68')


class Sink:
    def __init__(self, init):
        self.m, self.cpu = t23.make()
        self.m.add(0x3040000, 0x100); self.m.add(0x3050000, 0x100); self.m.add(0x3070000, 0x100)
        self.ST, self.OUT, self.IN = 0x3040000, 0x3050000, 0x3070000
        self.m.wr(self.ST, 16, init)

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, inp); m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000; cpu.X = [0]*32
        cpu.X[0] = 0x93; cpu.X[1] = self.ST; cpu.X[2] = self.IN
        cpu.X[3] = 8; cpu.X[4] = self.OUT; cpu.X[30] = 0xdead0000; cpu.pc = 0x1010484
        cpu.run(maxsteps=3000000)
        return m.rd(self.OUT, 8).to_bytes(8, 'little')


def collect(init, order):
    s = Sink(init)
    seq = OBS if order == 'phys' else sorted(OBS, key=lambda x: x[0])
    for e in seq:
        s.call(struct.pack('<II', e[0], e[1]))
    dseq = DOBS if order == 'phys' else sorted(DOBS, key=lambda x: x[0])
    return b''.join(s.call(struct.pack('<II', e[0], e[1])) for e in dseq)


COLL = {}
for onm, init in {'hint': hint, 'zero': bytes(16), 'sr0': SRAM[:16], 'sr32': SRAM[32:48],
                  'M0': M[:16], 'sn0': sessnonce[:16]}.items():
    for order in ('phys', 'rnd'):
        COLL['c_%s_%s' % (onm, order)] = collect(init, order)

H2 = {'hint': hint, 'cid': cid, 'M0': M[:16], 'M1': M[16:32], 'sr0': SRAM[:16], 'sr32': SRAM[32:48],
      'zero': bytes(16), 'sn0': sessnonce[:16], 'tn0': trnonce[:16], 'o0': oaep_pt[:16], 'sd0': sha_diag[:16]}
H4 = {'cid': cid, 'hint': hint, 'zero': bytes(16), 'sr32': SRAM[32:48], 'M0': M[:16], 'sn0': sessnonce[:16], 'tn0': trnonce[:16]}
H3 = {'M': M, 'Kout': K_outer, 'sha_der': sha_der, 'sesskey': sesskey, 'sha_diag': sha_diag, 'fwsha': fwsha,
      'trsha': trsha, 'sessnonce': sessnonce, 'sram0': SRAM[:32], 'sram16': SRAM[16:48], 'zero32': bytes(32),
      'oaep': oaep_pt, 'ptail': ptail, 'sosha': sosha, 'shaM': sha(M), 'csig': csig}
for k, v in COLL.items():
    H3[k] = v
H6 = dict(H3)
H6['diagpack'] = b''.join(struct.pack('<II', d[0], d[1]) for d in DOBS)
H6['obspack'] = b''.join(struct.pack('<II', e[0], e[1]) for e in OBS)
NON = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'sha_diag': sha_diag}
H5 = {'p180_114': struct.pack('<II', 180, 114), 'p199_114': struct.pack('<II', 199, 114),
      'p114_180': struct.pack('<II', 114, 180)}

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
AES_CACHE = {}
def tag_ok(key, aad):
    a = AES(key)
    h = int.from_bytes(a.encrypt_block(bytes(16)), 'big')
    y = 0
    for blk in blocks(aad) + blocks(ct):
        y = gmul(y ^ blk, h)
    y = gmul(y ^ (((len(aad)*8) << 64) | (len(ct)*8)), h)
    ek = int.from_bytes(a.encrypt_block(nonce12 + b'\x00\x00\x00\x01'), 'big')
    return (y ^ ek).to_bytes(16, 'big') == tag


t0 = time.time(); tried = hits = 0
def test(h2n, h2, h3n, h3, h6n, h6, h4n, h4, h5n, h5, h8n, h8):
    global tried, hits
    if len(h2) != 16 or len(h3) != 32 or len(h4) != 16 or len(h5) != 8 or len(h6) != 32 or len(h8) != 32:
        return
    g = gate(h2, h3, h6, h4, h8)
    key = sha(b'DIAL6-OUTER\x00', oaep_pt, h2, h3, sha_diag, h6, g, h8)
    aad = b'D6ENV\x00' + h4 + h5 + sha_diag
    tried += 1
    if tag_ok(key, aad):
        hits += 1
        print('HIT', h2n, h3n, h6n, h4n, h5n, h8n, flush=True)

# Stage 1: h2=hint, h4=cid, h5=p180_114, h8 = patchContext(key,h2,h6,nonce)
h2n, h2 = 'hint', hint; h4n, h4 = 'cid', cid; h5n, h5 = 'p180_114', H5['p180_114']
for non_n, non in NON.items():
    for h6n, h6 in H6.items():
        h8 = sha(b'D6PATCH\x00', non, sha_der, h2, h6)
        for h3n, h3 in H3.items():
            test(h2n, h2, h3n, h3, h6n, h6, h4n, h4, h5n, h5, 'pc_' + non_n, h8)
print('stage1', tried, hits, '%.1fs' % (time.time()-t0), flush=True)

# Stage 2: h8 independent from pool
H8P = dict(H6)
for h6n, h6 in H6.items():
    for h3n, h3 in H3.items():
        for h8n, h8 in H8P.items():
            test(h2n, h2, h3n, h3, h6n, h6, h4n, h4, h5n, h5, h8n, h8)
print('stage2', tried, hits, '%.1fs' % (time.time()-t0), flush=True)

# Stage 3: vary h2/h4/h5, h6 small set, h3 small set, h8 computed
H6S = {k: H6[k] for k in list(COLL)[:4] + ['M', 'sha_diag', 'sessnonce', 'sha_der', 'ptail', 'sesskey']}
H3S = {k: H3[k] for k in ['M', 'Kout', 'sha_der', 'sesskey', 'sha_diag', 'sessnonce', 'sram16', 'ptail', 'oaep', 'csig']}
for h2n, h2 in H2.items():
    for h4n, h4 in H4.items():
        for h5n, h5 in H5.items():
            for non_n, non in NON.items():
                for h6n, h6 in H6S.items():
                    h8 = sha(b'D6PATCH\x00', non, sha_der, h2, h6)
                    for h3n, h3 in H3S.items():
                        test(h2n, h2, h3n, h3, h6n, h6, h4n, h4, h5n, h5, 'pc', h8)
print('total', tried, hits, '%.1fs' % (time.time()-t0))
