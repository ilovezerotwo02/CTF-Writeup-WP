import struct, hashlib, zipfile, sys, time, json
sys.path.insert(0, '.')
import t23
from aesgcm import AES, gcm_decrypt
from gatetest import gate

apk = zipfile.ZipFile('../拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin')
der = open('priv.der', 'rb').read()
d6o1 = open('d6o1.bin', 'rb').read()
oaep_pt = open('oaep_pt.bin', 'rb').read()
sha = lambda b: hashlib.sha256(b).digest()

off = 12
recs = []
for i in range(struct.unpack_from('<I', arch, 8)[0]):
    r = (arch[off:off+16], arch[off+16:off+32])
    tl, sl = struct.unpack_from('<II', arch, off+32)
    recs.append(r + (arch[off+40:off+40+tl], arch[off+40+tl:off+40+tl+sl]))
    off += 40 + tl + sl
cid, hint, tr, se = recs[0]
pe = struct.unpack_from('<I', se, 96)[0]
ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28
M = out40[:32]
sha_diag = sha(diag); sha_der = sha(der)
sessnonce = se[16:48]; trnonce = tr[32:64]
K = sha(b'DIAL4-ENVELOPE' + b'\x00' + M + trnonce + sha(fw) + sha(tr))

M32 = 0xffffffff


def enc(a, b):
    q = ((a * 0x24924925) & 0xffffffffffffffff) >> 32
    q = (q + ((a - q) >> 1)) & M32
    q >>= 2
    base = (a + q - q * 8) & M32
    A = (b * 0x9e37 + a * 0x6d2b + 0x1f3d) & M32
    v = ((A << ((base + 1) & 31)) & 0xfffe) | ((A & 0xffff) >> ((base ^ 0xf) & 31))
    return (v ^ 0xa73d) & 0xffff


nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(nobs)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16*i) for i in range(4)]
INVM = {r: {enc(r, x): x for x in range(0x10000)} for r in range(24)}
SR = {e[0]: INVM[e[0]][e[3]] for e in OBS + DOBS}
SRAM = b''.join(struct.pack('<H', SR[r]) for r in range(24))

p = 6 + struct.unpack_from('<H', d6o1, 4)[0]
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]

Rr = 0xE1 << 120


def gmul(x, y):
    v = 0
    for i in range(127, -1, -1):
        if (y >> i) & 1:
            v ^= x
        x = ((x >> 1) ^ Rr) if (x & 1) else (x >> 1)
    return v


def blocks_of(b):
    return [int.from_bytes(b[i:i+16] + bytes(16 - len(b[i:i+16])), 'big') for i in range(0, len(b), 16)]


def tagcheck(key, aad):
    aes = AES(key)
    h = int.from_bytes(aes.encrypt_block(bytes(16)), 'big')
    y = 0
    for blk in blocks_of(aad) + blocks_of(ct):
        y = gmul(y ^ blk, h)
    y = gmul(y ^ (((len(aad) * 8) << 64) | (len(ct) * 8)), h)
    ek = int.from_bytes(aes.encrypt_block(nonce12 + b'\x00\x00\x00\x01'), 'big')
    return (y ^ ek).to_bytes(16, 'big') == tag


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
        cpu.X[0], cpu.X[1], cpu.X[2], cpu.X[3], cpu.X[4] = 0x93, self.ST, self.IN, 8, self.OUT
        cpu.X[30] = 0xdead0000
        cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        return m.rd(self.OUT, 8).to_bytes(8, 'little')

    def st(self):
        return self.m.rd(self.ST, 16).to_bytes(16, 'little')


OBS_R = sorted(OBS, key=lambda e: e[0])
DOBS_R = sorted(DOBS, key=lambda e: e[0])
INITS = {'hint': hint, 'zero': bytes(16), 'lost': SRAM[32:48], 'M0': M[:16], 'M1': M[16:],
         'cid': cid, 's0': sessnonce[:16], 't0': trnonce[:16], 'sr0': SRAM[0:16], 'sr1': SRAM[16:32],
         'hd0': sha_diag[:16], 'der0': sha_der[:16]}

H6 = {}
for iname, iv in INITS.items():
    for oname, order in (('phys', OBS), ('round', OBS_R)):
        s = Sink(iv)
        pre = s.st()
        arc_resp = [s.call(o[0], o[1]) for o in order]
        mid = s.st()
        d_resp = [s.call(o[0], o[1]) for o in DOBS_R]
        post = s.st()
        base = '%s_%s' % (iname, oname)
        H6[base + '_dresp'] = b''.join(d_resp)
        H6[base + '_arc4'] = b''.join(arc_resp[-4:])
        H6[base + '_st2'] = mid + post
        H6[base + '_st1'] = pre + mid
        H6[base + '_midpost'] = mid + post
        H6[base + '_mid16d'] = mid + b''.join(d_resp)[:16]
        H6[base + '_last2st'] = post + mid
# literal packs
H6['pack_round'] = b''.join(struct.pack('<II', o[0], o[1]) for o in DOBS_R)
H6['pack_phys'] = b''.join(struct.pack('<II', o[0], o[1]) for o in DOBS)
H6['pack_stim'] = b''.join(struct.pack('<II', o[1], o[0]) for o in DOBS_R)
H6['pack_arc4'] = b''.join(struct.pack('<II', o[0], o[1]) for o in OBS_R[-4:])
H6 = {k: v for k, v in H6.items() if len(v) == 32}
print('h6 pool', len(H6), flush=True)

H2 = dict(INITS)
H3 = {'M': M, 'K': K, 'snonce': sessnonce, 'tnonce': trnonce, 'shaM': sha(M), 'shaS': sha(SRAM),
      'sram0': SRAM[0:32], 'sram16': SRAM[16:48], 'shaTR': sha(tr), 'ptail': open('ptail.bin','rb').read(),
      'out40a': out40[0:32], 'sesha': sha(se[:pe])}
H4 = {'cid': cid, 'hint': hint, 'lost': SRAM[32:48], 'M0': M[:16], 'M1': M[16:],
      's0': sessnonce[:16], 't0': trnonce[:16], 'zero': bytes(16), 'sr0': SRAM[0:16], 'sr1': SRAM[16:32]}
NON = {'sess': sessnonce, 'tr': trnonce, 'M': M, 'shaS': sha(SRAM), 'shaM': sha(M)}
H5 = {'opseq': struct.pack('<II', 180, 114)}

t0 = time.time(); tried = 0
for h6n, h6 in H6.items():
    for h2n, h2 in H2.items():
        for nn, nb in NON.items():
            h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h6)
            for h4n, h4 in H4.items():
                aad = b'D6ENV\x00' + h4 + H5['opseq'] + sha_diag
                for h3n, h3 in H3.items():
                    g = gate(h2, h3, h6, h4, h8)
                    key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
                    tried += 1
                    if tagcheck(key, aad):
                        print('*** HIT h6=%s h2=%s h4=%s non=%s h3=%s' % (h6n, h2n, h4n, nn, h3n))
                        print('PT:', gcm_decrypt(key, nonce12, ct, tag, aad))
                        sys.exit(0)
    print('..%s tried=%d %.0fs' % (h6n, tried, time.time()-t0), flush=True)
print('miss', tried, round(time.time()-t0, 1))
