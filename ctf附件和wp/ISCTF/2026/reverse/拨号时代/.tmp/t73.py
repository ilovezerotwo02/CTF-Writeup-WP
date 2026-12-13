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
so = apk.read('lib/arm64-v8a/libdial.so')
dex = apk.read('classes.dex')
cls_sig = apk.read('assets/classes.sig')
der = open('priv.der', 'rb').read()
d6o1 = open('d6o1.bin', 'rb').read()
oaep_pt = open('oaep_pt.bin', 'rb').read()
sha = lambda b: hashlib.sha256(b).digest()

cnt = struct.unpack_from('<I', arch, 8)[0]
off = 12
for i in range(cnt):
    _cid = arch[off:off+16]; _hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    _tr = arch[off+40:off+40+tl]; _se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl
    if i == 0:
        cid, hint, tr, se = _cid, _hint, _tr, _se
        pe = struct.unpack_from('<I', se, 96)[0]

ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28
M = out40[:32]
sha_diag = sha(diag); sha_der = sha(der)
sessnonce = se[16:48]; trnonce = tr[32:64]

M32 = 0xffffffff


def enc(a, b):
    q = ((a * 0x24924925) & 0xffffffffffffffff) >> 32
    q = (q + ((a - q) >> 1)) & M32
    q >>= 2
    base = (a + q - q * 8) & M32
    A = (b * 0x9e37 + a * 0x6d2b + 0x1f3d) & M32
    v = ((A << ((base + 1) & 31)) & 0xfffe) | ((A & 0xffff) >> ((base ^ 0xf) & 31))
    v ^= 0xa73d
    if a & 1:
        v = ((v & 0xff) << 8) | ((v >> 8) & 0xff)
    return v & 0xffff


nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]
INV = {}
for r in set([e[0] for e in OBS] + [e[0] for e in DOBS]):
    INV[r] = {enc(r, x): x for x in range(0x10000)}
SR = {e[0]: INV[e[0]][e[3]] for e in OBS + DOBS}
SRAM = b''.join(struct.pack('<H', SR[r]) for r in range(24))

p = 6 + struct.unpack_from('<H', d6o1, 4)[0]
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]


class Sink:
    def __init__(self, init16):
        self.m, self.cpu = t23.make()
        for a in (0x3040000, 0x3050000, 0x3070000):
            self.m.add(a, 0x100)
        self.ST, self.OUT, self.IN = 0x3040000, 0x3050000, 0x3070000
        self.m.wr(self.ST, 16, init16)

    def call(self, a, b):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, struct.pack('<II', a, b))
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000
        cpu.X = [0] * 32
        cpu.X[0], cpu.X[1], cpu.X[2] = 0x93, self.ST, self.IN
        cpu.X[3], cpu.X[4] = 8, self.OUT
        cpu.X[30] = 0xdead0000
        cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        return m.rd(self.OUT, 8).to_bytes(8, 'little')


def main2(init16, obs):
    """relay.lua main/2: feed all obs, return concat of the 8-byte records."""
    s = Sink(init16)
    return b''.join(s.call(o[0], o[1]) for o in obs)


C16 = {'hint': hint, 'cid': cid, 'sram_saved': SRAM[32:48], 'M0': M[:16], 'M1': M[16:],
       'sn0': sessnonce[:16], 'sn1': sessnonce[16:], 'tn0': trnonce[:16], 'tn1': trnonce[16:],
       'o40a': out40[0:16], 'o40b': out40[16:32], 'zero': bytes(16),
       'shas0': sha(SRAM)[:16], 'shas1': sha(SRAM)[16:]}
C32 = {'M': M, 'o40': out40[8:40], 'sram0': SRAM[0:32], 'sram8': SRAM[8:40], 'sram16': SRAM[16:48],
       'shaM': sha(M), 'shaS': sha(SRAM), 'sesha': sha(se[:pe]), 'trsha': sha(tr),
       'shader': sha_der, 'clssig': cls_sig, 'fwsha': sha(fw), 'sosha': sha(so), 'dexsha': sha(dex),
       'snonce': sessnonce, 'trnonce': trnonce, 'oaep': oaep_pt, 'zero': bytes(32),
       'saved2': SRAM[32:48] * 2}

# hex6 = main2 over the whole 24-observation list, for each plausible sink init
H6 = {}
for iname in ('zero', 'hint', 'cid', 'sram_saved', 'M0', 'M1', 'sn0', 'tn0'):
    iv = C16[iname]
    for oname, obs in (('arc_diag', OBS + DOBS), ('rnd', sorted(OBS, key=lambda x: x[0]) + DOBS),
                       ('diag_only', DOBS), ('arc_only', OBS)):
        r = main2(iv, obs)
        if len(r) == 32:
            H6['%s_%s' % (iname, oname)] = r
# hex5 = main2 over a single (op,seq) observation
H5 = {}
for iname in ('zero', 'hint', 'sram_saved'):
    for (o, q) in ((180, 114), (114, 180)):
        s = Sink(C16[iname])
        H5['%s_%d_%d' % (iname, o, q)] = s.call(o, q)
H5['json'] = struct.pack('<II', 180, 114)
H5['sw'] = struct.pack('<II', 114, 180)
H5['sram_saved'] = SRAM[32:48]

NON = {'sess': sessnonce, 'tr': trnonce, 'M': M, 'shaS': sha(SRAM), 'shaM': sha(M),
       'saved2': SRAM[32:48] * 2, 'zero': bytes(32), 'sesha': sha(se[:pe])}

tried = 0
for h5n, h5 in H5.items():
    if len(h5) != 8:
        print('bad h5', h5n, len(h5)); continue
    for h2n, h2 in C16.items():
        for h4n, h4 in C16.items():
            for nn, nb in NON.items():
                for h6n, h6 in H6.items():
                    h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h6)   # 3rd arg is hex6
                    for h3n, h3 in C32.items():
                        g = gate(h2, h3, h6, h4, h8)
                        key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
                        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                        tried += 1
                        if tag_of(key, nonce12, ct, aad) == tag:
                            print('*** HIT h5=%s h2=%s h4=%s non=%s h3=%s h6=%s' % (h5n, h2n, h4n, nn, h3n, h6n))
                            print('PT:', gcm_decrypt(key, nonce12, ct, tag, aad))
                            sys.exit(0)
                    if tried % 20000 == 0:
                        print('  ..', tried, flush=True)
print('tried', tried, 'miss')
