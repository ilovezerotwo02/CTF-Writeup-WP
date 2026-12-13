"""Staged search for the inner D6O1 params (correct patchContext for hex8)."""
import struct, hashlib, zipfile, sys, itertools, time
sys.path.insert(0, '.')
import arm64, t23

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
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(20)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16*i) for i in range(4)]
ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28, hex(ret)
M = out40[:32]
trnonce = tr[32:64]; sessnonce = se[16:48]
sha_diag = sha(diag); sha_der = sha(der); fwsha = sha(fw); trsha = sha(tr)
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')
SR = [0x8adf, 0xf9f3, 0xc9a2, 0x50d0, 0x67f6, 0x6c77, 0x66d7, 0xa654, 0x2d19, 0x1042,
      0xfecc, 0x8484, 0xfab6, 0x6d91, 0x6500, 0x491a, 0x6326, 0xaae7, 0x0e4a, 0xdfe1,
      0x4e73, 0x81f6, 0xee20, 0x211b]
print('M', M.hex())


# ---- pure-python op 0xc7 encoder ----
def rev16(w):
    return ((w & 0xff) << 8) | ((w >> 8) & 0xff)


def enc(a, b):
    q = ((a * 0x24924925) & (M32 << 32)) >> 32
    q = (q + ((a - q) >> 1)) & M32
    q >>= 2
    base = (a + q - q * 8) & M32
    A = (b * 0x9e37 + a * 0x6d2b + 0x1f3d) & M32
    v = ((A << ((base + 1) & 31)) & 0xfffe) | ((A & 0xffff) >> ((base ^ 0xf) & 31))
    v ^= 0xa73d
    if a & 1:
        v = rev16(v)
    return v & 0xffff


def rec_c7(a, b):
    v = enc(a, b)
    return bytes([(a & 1) << 2, 8, 0, 0x41, v & 0xff, (v >> 8) & 0xff, 0, 0])


# ---- op 0x93 sink ----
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


INITS = {
    'hint': hint, 'cid': cid, 'zero': bytes(16), 'M0': M[:16], 'M1': M[16:],
    'sn0': sessnonce[:16], 'sn1': sessnonce[16:], 'tn0': trnonce[:16], 'tn1': trnonce[16:],
    'sd0': sha_diag[:16], 'sd1': sha_diag[16:],
    'o0': bytes.fromhex('14a732c614c7ab19803842f0e0071659'),
    'o1': bytes.fromhex('dccb6c4a9406aa3ef7eef42ae9da8d68'),
}

H6 = {}
# A: op 0xc7 record-concat over diag (round-sorted), word = recovered SRAM word
H6['c7_diag_sram'] = b''.join(rec_c7(d[0], SR[d[0]]) for d in sorted(DOBS, key=lambda e: e[0]))
H6['c7_diag_stim'] = b''.join(rec_c7(d[0], d[1]) for d in sorted(DOBS, key=lambda e: e[0]))
H6['c7_diag_stim_low'] = b''.join(rec_c7(d[0], d[1] & 0xffff) for d in sorted(DOBS, key=lambda e: e[0]))
# B: op 0x93 sink
for nm, v in INITS.items():
    s = Sink(v)
    for e in sorted(OBS, key=lambda x: x[0]):
        s.call(struct.pack('<II', e[0], e[1]))
    d = [s.call(struct.pack('<II', e[0], e[1]))[1] for e in sorted(DOBS, key=lambda x: x[0])]
    st = s.m.rd(s.ST, 16).to_bytes(16, 'little')
    H6['s93_%s_diag' % nm] = b''.join(d)
    H6['s93_%s_state' % nm] = st + st
    H6['s93_%s_st2d' % nm] = st + d[0] + d[1]
# C: arithmetic
H6['M'] = M; H6['sessnonce'] = sessnonce; H6['trnonce'] = trnonce
H6['sram0'] = SRAM[:32]; H6['sram16'] = SRAM[16:48]
H6['diagpack'] = b''.join(struct.pack('<II', d[0], d[1]) for d in DOBS)
H6['obspack'] = b''.join(struct.pack('<II', o[0], o[1]) for o in sorted(OBS, key=lambda e: e[0]))[:32]
H6['zero32'] = bytes(32); H6['sha_diag'] = sha_diag
H6 = {k: v for k, v in H6.items() if len(v) == 32}
print('H6 pool', len(H6))

H2 = {'hint': hint, 'cid': cid, 'M0': M[:16], 'M1': M[16:], 'zero': bytes(16),
      'sn0': sessnonce[:16], 'sd0': sha_diag[:16], 'sram32': SRAM[32:48],
      'o0': INITS['o0']}
H4 = {'cid': cid, 'hint': hint, 'sn0': sessnonce[:16], 'zero': bytes(16),
      'M0': M[:16], 'sd0': sha_diag[:16], 'sram32': SRAM[32:48]}
H3 = {'M': M, 'sessnonce': sessnonce, 'trnonce': trnonce, 'sha_diag': sha_diag,
      'sram0': SRAM[:32], 'sram16': SRAM[16:48], 'zero32': bytes(32),
      'fwsha': fwsha, 'trsha': trsha, 'shaM': sha(M), 'shaSN': sha(sessnonce)}
NON = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'sha_diag': sha_diag, 'zero32': bytes(32)}
H5 = {'op180seq114': struct.pack('<II', 180, 114), 'op199seq114': struct.pack('<II', 199, 114),
      'seq114op180': struct.pack('<II', 114, 180), 'seq114op199': struct.pack('<II', 114, 199)}

from aesgcm import AES
from gatetest import gate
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
    y = gmul(y ^ ((len(aad) * 8) << 64 | (len(ct) * 8)), h)
    ek = int.from_bytes(a.encrypt_block(nonce + b'\x00\x00\x00\x01'), 'big')
    return (y ^ ek).to_bytes(16, 'big')


d6 = open('d6o1.bin', 'rb').read()
rsalen = struct.unpack_from('<H', d6, 4)[0]
nonce12 = d6[6+rsalen:6+rsalen+12]
body = d6[6+rsalen+14:]
ct = body[:-16]; tag = body[-16:]
oaep_pt = bytes.fromhex('14a732c614c7ab19803842f0e0071659dccb6c4a9406aa3ef7eef42ae9da8d68')

t0 = time.time(); tried = 0; hits = []


def attempt(h2, h3, h4, h5, h6, non):
    global tried
    h8 = sha(b'D6PATCH\x00', non, sha_der, h2, h6)
    g = gate(h2, h3, h6, h4, h8)
    key = sha(b'DIAL6-OUTER\x00', oaep_pt, h2, h3, sha_diag, h6, g, h8)
    aad = b'D6ENV\x00' + h4 + h5 + sha_diag
    tried += 1
    return tag_of(key, nonce12, ct, aad) == tag


# stage A: most plausible fixed (h2=hint,h3=M,h4=cid,non=sessnonce) x all h6 x all h5
for n6, h6 in H6.items():
    for n5, h5 in H5.items():
        if attempt(hint, M, cid, h5, h6, sessnonce):
            hits.append((n6, n5)); print('HIT-A', hits[-1])
print('stageA tried', tried, 'hits', len(hits), '%.1fs' % (time.time() - t0))

# stage B: full product
if not hits:
    for (n2, h2), (n3, h3), (n4, h4), (n5, h5), (n6, h6), (nn, non) in itertools.product(
            H2.items(), H3.items(), H4.items(), H5.items(), H6.items(), NON.items()):
        if len(h2) != 16 or len(h3) != 32 or len(h4) != 16 or len(h6) != 32 or len(non) != 32:
            continue
        if attempt(h2, h3, h4, h5, h6, non):
            hits.append((n2, n3, n4, n5, n6, nn)); print('HIT-B', hits[-1]); break
    print('total tried', tried, 'hits', len(hits), '%.1fs' % (time.time() - t0))
