"""Broad but structured search for inner D6O1 params, using correct patchContext for hex8."""
import struct, hashlib, zipfile, sys, itertools, time
sys.path.insert(0, '.')
import arm64, t23, t20

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin')
der = open('priv.der', 'rb').read()

M32 = 0xffffffff
sha = lambda *a: hashlib.sha256(b''.join(a)).digest()

def parse_arch():
    n = struct.unpack_from('<I', arch, 8)[0]
    off = 12; out = []
    for _ in range(n):
        cid = arch[off:off+16]; hint = arch[off+16:off+32]
        tl, sl = struct.unpack_from('<II', arch, off+32)
        tr = arch[off+40:off+40+tl]; se = arch[off+40+tl:off+40+tl+sl]
        off += 40 + tl + sl
        out.append((cid, hint, tr, se))
    return out

RECS = parse_arch()
cid, hint, tr, se = RECS[0]
pe = struct.unpack_from('<I', se, 96)[0]
nobs, nobs2 = struct.unpack_from('<I', tr, 12)[0], 0
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(20)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16*i) for i in range(4)]

ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28, hex(ret)
M = out40[:32]
trnonce = tr[32:64]; sessnonce = se[16:48]
sha_diag = sha(diag); sha_der = sha(der); fwsha = sha(fw)
trsha = sha(tr)
print('M', M.hex())
print('sessnonce', sessnonce.hex())

# ---------------- op 0x93 sink (state carries across calls) ----------------
class Sink:
    def __init__(self, init):
        self.m, self.cpu = t23.make()
        self.m.add(0x3040000, 0x100); self.m.add(0x3050000, 0x100); self.m.add(0x3070000, 0x100)
        self.ST = 0x3040000; self.OUT = 0x3050000; self.IN = 0x3070000
        self.m.wr(self.ST, 16, init)
    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000; cpu.X = [0]*32
        cpu.X[0] = 0x93; cpu.X[1] = self.ST; cpu.X[2] = self.IN
        cpu.X[3] = 8; cpu.X[4] = self.OUT
        cpu.X[30] = 0xdead0000; cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        return cpu.X[0] & M32, m.rd(self.OUT, 8).to_bytes(8, 'little')

def collect(init, order='round', swap=False, which='diag'):
    s = Sink(init)
    obs = sorted(OBS, key=lambda e: e[0]) if order == 'round' else list(OBS)
    dob = sorted(DOBS, key=lambda e: e[0]) if order == 'round' else list(DOBS)
    outs = []
    for e in obs:
        a, b = (e[1], e[0]) if swap else (e[0], e[1])
        s.call(struct.pack('<II', a, b))
    d = []
    for e in dob:
        a, b = (e[1], e[0]) if swap else (e[0], e[1])
        r, o = s.call(struct.pack('<II', a, b))
        d.append(o)
    st = s.m.rd(s.ST, 16).to_bytes(16, 'little')
    if which == 'diag':
        return b''.join(d), st
    if which == 'state2':
        return st + st, st
    if which == 'state1':
        return st + d[0] + d[1], st
    return b''.join(d), st

INITS = {
    'hint': hint, 'cid': cid, 'zero': bytes(16),
    'M0': M[:16], 'M1': M[16:], 'oaep0': bytes.fromhex('14a732c614c7ab19803842f0e0071659'),
    'oaep1': bytes.fromhex('dccb6c4a9406aa3ef7eef42ae9da8d68'),
    'sn0': sessnonce[:16], 'sn1': sessnonce[16:],
    'tn0': trnonce[:16], 'tn1': trnonce[16:],
    'sd0': sha_diag[:16], 'sd1': sha_diag[16:],
    'hint_rev': hint[::-1],
}
H6 = {}
for nm, v in INITS.items():
    for order in ('round', 'phys'):
        for swap in (False, True):
            for which in ('diag', 'state2', 'state1'):
                try:
                    c, st = collect(v, order, swap, which)
                except Exception as e:
                    continue
                if len(c) == 32:
                    H6['%s_%s_%d_%s' % (nm, order, swap, which)] = c
print('H6 pool', len(H6))

# extra hex6 candidates: packed SRAM / diag pairs
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')
H6['sram0'] = SRAM[:32]; H6['sram8'] = SRAM[8:40]; H6['sram16'] = SRAM[16:48]
H6['diagpack'] = b''.join(struct.pack('<II', d[0], d[1]) for d in DOBS)
H6['diagpackS'] = b''.join(struct.pack('<II', d[1], d[0]) for d in DOBS)
H6['obspack'] = b''.join(struct.pack('<II', o[0], o[1]) for o in sorted(OBS, key=lambda e: e[0]))[:32]
H6['M'] = M; H6['sessnonce'] = sessnonce; H6['trnonce'] = trnonce; H6['sha_diag'] = sha_diag
H6['zero32'] = bytes(32)
H6 = {k: v for k, v in H6.items() if len(v) == 32}

H2 = dict(INITS)
H4 = {'cid': cid, 'hint': hint, 'sn0': sessnonce[:16], 'zero': bytes(16),
      'M0': M[:16], 'sd0': sha_diag[:16], 'SRAM32': SRAM[32:48]}
H3 = {'M': M, 'sessnonce': sessnonce, 'trnonce': trnonce, 'sha_diag': sha_diag,
      'SRAM0': SRAM[:32], 'SRAM16': SRAM[16:48], 'zero32': bytes(32),
      'fwsha': fwsha, 'trsha': trsha, 'shaM': sha(M), 'shaSN': sha(sessnonce)}
for k in ('diagpack', 'diagpackS', 'sram0', 'sram16'):
    H3[k] = H6[k]
NON = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'sha_diag': sha_diag, 'zero32': bytes(32)}

# ---------------- fast gcm tag ----------------
from aesgcm import AES
R = 0xE1 << 120
def gmul(x, y):
    z = 0; v = y
    for i in range(127, -1, -1):
        if (x >> i) & 1:
            z ^= v
        v = (v >> 1) ^ R if v & 1 else v >> 1
    return z
def blocks(b):
    b = b + b'\x00' * ((-len(b)) % 16)
    return [int.from_bytes(b[i:i+16], 'big') for i in range(0, len(b), 16)]
def tag_of(key, nonce, ct, aad):
    a = AES(key)
    h = int.from_bytes(a.encrypt_block(bytes(16)), 'big')
    y = 0
    for blk in blocks(aad) + blocks(ct):
        y = gmul(y ^ blk, h)
    lb = (len(aad) * 8) << 64 | (len(ct) * 8)
    y = gmul(y ^ lb, h)
    ek = int.from_bytes(a.encrypt_block(nonce + b'\x00\x00\x00\x01'), 'big')
    return (y ^ ek).to_bytes(16, 'big')

# D6O1 inner
d6 = open('d6o1.bin', 'rb').read()
rsalen = struct.unpack_from('<H', d6, 4)[0]
nonce12 = d6[6+rsalen:6+rsalen+12]
i = struct.unpack_from('<H', d6, 6+rsalen+12)[0]
body = d6[6+rsalen+14:]
ct = body[:-16]; tag = body[-16:]
oaep_pt = bytes.fromhex('14a732c614c7ab19803842f0e0071659dccb6c4a9406aa3ef7eef42ae9da8d68')
print('ct', ct.hex(), 'tag', tag.hex(), 'nonce12', nonce12.hex())

t0 = time.time(); tried = 0; hits = []
for (n2, h2), (n3, h3), (n4, h4), (n6, h6), (nn, non) in itertools.product(H2.items(), H3.items(), H4.items(), H6.items(), NON.items()):
    if len(h2) != 16 or len(h3) != 32 or len(h4) != 16 or len(h6) != 32 or len(non) != 32:
        continue
    h8 = sha(b'D6PATCH\x00', non, sha_der, h2, h6)
    from gatetest import gate
    g = gate(h2, h3, h6, h4, h8)
    key = sha(b'DIAL6-OUTER\x00', oaep_pt, h2, h3, sha_diag, h6, g, h8)
    aad = b'D6ENV\x00' + h4 + struct.pack('<II', 180, 114) + sha_diag
    tried += 1
    if tag_of(key, nonce12, ct, aad) == tag:
        hits.append((n2, n3, n4, n6, nn))
        print('HIT', hits[-1])
print('tried', tried, 'hits', len(hits), '%.1fs' % (time.time() - t0))
