import struct, hashlib, zipfile, sys, itertools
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
pool = apk.read('assets/pool.snapshot')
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
sha_diag = sha(diag)
sha_der = sha(der)
sessnonce = se[16:48]
trnonce = tr[32:64]

# recover SRAM words via stateless enc inverse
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
SR = {}
for (rnd, stim, port, cap) in OBS + DOBS:
    SR[rnd] = INV[rnd][cap]
SRAM = b''.join(struct.pack('<H', SR[r]) for r in range(24))
SRAM_SAVED = SRAM[32:48]
print('SRAM', SRAM.hex())

# inner envelope
p = 6 + struct.unpack_from('<H', d6o1, 4)[0]
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]
print('d6o1 nonce', nonce12.hex(), 'ct', len(ct), 'tag', tag.hex())


class Sink:
    def __init__(self, init16):
        self.m, self.cpu = t23.make()
        for a in (0x3040000, 0x3050000, 0x3070000):
            self.m.add(a, 0x100)
        self.ST, self.OUT, self.IN = 0x3040000, 0x3050000, 0x3070000
        self.m.wr(self.ST, 16, init16)

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, inp)
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000
        cpu.X = [0] * 32
        cpu.X[0], cpu.X[1], cpu.X[2] = 0x93, self.ST, self.IN
        cpu.X[3], cpu.X[4] = 8, self.OUT
        cpu.X[30] = 0xdead0000
        cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        return self.m.rd(self.OUT, 8).to_bytes(8, 'little')


def collect_outs(init16, first, second, swap=False):
    s = Sink(init16)
    for (rnd, stim, port, cap) in first:
        a, b = (stim, rnd) if swap else (rnd, stim)
        s.call(struct.pack('<II', a, b))
    outs = []
    for (rnd, stim, port, cap) in second:
        a, b = (stim, rnd) if swap else (rnd, stim)
        outs.append(s.call(struct.pack('<II', a, b)))
    return b''.join(outs)


INIT16 = {
    'zero': bytes(16), 'hint': hint, 'cid': cid, 'sram_saved': SRAM_SAVED,
    'M0': M[:16], 'M1': M[16:], 'sn0': sessnonce[:16], 'sn1': sessnonce[16:],
    'tn0': trnonce[:16], 'tn1': trnonce[16:],
}
H6 = {}
for iname, iv in INIT16.items():
    for fname, first in (('arc', OBS), ('rnd', sorted(OBS, key=lambda x: x[0])), ('none', [])):
        for swap in (False, True):
            H6['%s_%s_%s' % (iname, fname, 'sw' if swap else 'ns')] = collect_outs(iv, first, DOBS, swap)
            H6['%s_%s_%sd0' % (iname, fname, 'sw' if swap else 'ns')] = collect_outs(iv, [], DOBS, swap)
print('h6 candidates', len(H6))

C16 = {
    'hint': hint, 'cid': cid, 'sram_saved': SRAM_SAVED, 'M0': M[:16], 'M1': M[16:],
    'shaM0': sha(M)[:16], 'shaM1': sha(M)[16:], 'shaS0': sha(SRAM)[:16], 'shaS1': sha(SRAM)[16:],
    'sn0': sessnonce[:16], 'sn1': sessnonce[16:], 'tn0': trnonce[:16], 'tn1': trnonce[16:],
    'sesha0': sha(se[:pe])[:16], 'sesha1': sha(se[:pe])[16:],
    'trsha0': sha(tr)[:16], 'trsha1': sha(tr)[16:],
    'o40a': out40[0:16], 'o40b': out40[16:32], 'o40c': out40[24:40],
    'zero': bytes(16),
}
C32 = {
    'M': M, 'o40': out40[8:40], 'sram0': SRAM[0:32], 'sram8': SRAM[8:40], 'sram16': SRAM[16:48],
    'shaM': sha(M), 'shaS': sha(SRAM), 'sesha': sha(se[:pe]), 'trsha': sha(tr), 'shader': sha_der,
    'ptail': bytes.fromhex('f5d0530466d7a88cd38408452eee7e1ddfd16d9470ed820d4b69dd4ba682b3b4'),
    'clssig': cls_sig, 'fwsha': sha(fw), 'sosha': sha(so), 'dexsha': sha(dex),
    'snonce': sessnonce, 'trnonce': trnonce, 'oaep': oaep_pt,
    'zero': bytes(32), 'sram_saved16x2': SRAM_SAVED + SRAM_SAVED,
}
NON = {'sess': sessnonce, 'tr': trnonce, 'M': M, 'shaS': sha(SRAM), 'shaM': sha(M),
       'sram_saved': SRAM_SAVED + SRAM_SAVED, 'zero': bytes(32), 'sesha': sha(se[:pe])}
H5 = {'json': struct.pack('<II', 180, 114), 'json_sw': struct.pack('<II', 114, 180),
      'tail': struct.pack('<II', 0xc7, 0x72), 'zero': bytes(8)}


def attempt(h2, h3, h4, h5, h6, nb):
    h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h3)
    g = gate(h2, h3, h6, h4, h8)
    key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
    aad = b'D6ENV\x00' + h4 + h5 + sha_diag
    return tag_of(key, nonce12, ct, aad) == tag, key, aad


def search(h2names, h4names, nonnames, h5names, h3names=None, h6names=None):
    tried = 0
    h3n = h3names or list(C32)
    h6n = h6names or list(H6)
    for a in h2names:
        h2 = C16[a]
        for b in h4names:
            h4 = C16[b]
            for c in nonnames:
                nb = NON[c]
                h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + C32['M'])
                for d in h5names:
                    h5 = H5[d]
                    for e in h3n:
                        h3 = C32[e]
                        for f in h6n:
                            h6 = H6[f]
                            h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h3)
                            g = gate(h2, h3, h6, h4, h8)
                            key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
                            aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                            tried += 1
                            if tag_of(key, nonce12, ct, aad) == tag:
                                print('*** HIT h2=%s h4=%s non=%s h5=%s h3=%s h6=%s' % (a, b, c, d, e, f))
                                print('PT:', gcm_decrypt(key, nonce12, ct, tag, aad))
                                return True
    print('tried', tried, 'miss')
    return False


print('--- stage1: h2=hint h4=cid non=sess h5=json, h3 x h6')
if search(['hint'], ['cid'], ['sess'], ['json']):
    sys.exit(0)
print('--- stage2: vary h4')
if search(['hint'], list(C16), ['sess'], ['json']):
    sys.exit(0)
print('--- stage3: vary nonce')
if search(['hint'], ['cid'], list(NON), ['json']):
    sys.exit(0)
