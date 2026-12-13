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
der = open('priv.der', 'rb').read()
d6o1 = open('d6o1.bin', 'rb').read()
oaep_pt = open('oaep_pt.bin', 'rb').read()
sha = lambda b: hashlib.sha256(b).digest()
sha_diag = sha(diag)
sha_der = sha(der)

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
sessnonce = se[16:48]
trnonce = tr[32:64]

nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]


class Sink:
    def __init__(self):
        self.m, self.cpu = t23.make()
        self.m.add(0x3040000, 0x100)
        self.m.add(0x3050000, 0x100)
        self.m.add(0x3070000, 0x100)
        self.ST = 0x3040000
        self.OUT = 0x3050000
        self.IN = 0x3070000
        self.m.wr(self.ST, 16, bytes(16))

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, inp)
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000
        cpu.X = [0] * 32
        cpu.X[0] = 0x93
        cpu.X[1] = self.ST
        cpu.X[2] = self.IN
        cpu.X[3] = 8
        cpu.X[4] = self.OUT
        cpu.X[30] = 0xdead0000
        cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        return cpu.X[0] & 0xffffffff, m.rd(self.OUT, 8).to_bytes(8, 'little')


# collect candidates: various orderings fed into the sink
def replay(order, use_stim=True):
    s = Sink()
    outs = []
    for (rnd, stim, port, cap) in order:
        _, o = s.call(struct.pack('<II', rnd, stim))
        outs.append(o)
    return s, outs


cands = {}
for nm, order in (('phys', OBS), ('round', sorted(OBS, key=lambda x: x[0]))):
    s, outs = replay(order)
    st = s.m.rd(s.ST, 16).to_bytes(16, 'little')
    # variants: state, last-8 outputs concat, diag outputs
    dg = []
    for (rnd, stim, port, cap) in DOBS:
        _, o = s.call(struct.pack('<II', rnd, stim))
        dg.append(o)
    candidates = {
        nm + '_diag_out': b''.join(dg),
        nm + '_state_x2': st + st,
        nm + '_state_M0': st + M[:16],
        nm + '_last4': b''.join(outs[-4:]),
        nm + '_first4': b''.join(outs[:4]),
    }
    for k, v in candidates.items():
        cands[k] = v

# hex5
hex5 = struct.pack('<II', 180, 114).hex().encode()

assert d6o1[:4] == b'D6O1'
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
p = 6 + rsalen
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]

H2 = {'hint': hint, 'cid': cid, 'M0_16': M[:16]}
H4 = {'cid': cid, 'hint': hint, 'M0_16': M[:16], 'lost16': struct.pack('<8H', 0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b)}
H3 = {'M': M, 'hex6dup': None}

tried = hits = 0
for h6n, h6b in cands.items():
    if len(h6b) != 32:
        print('skip', h6n, len(h6b)); continue
    for h2n, h2 in H2.items():
        for h4n, h4 in H4.items():
            for h3n in ('M', 'dup'):
                h3 = M if h3n == 'M' else h6b
                for nn, nb in (('sess', sessnonce), ('tr', trnonce), ('M', M)):
                    h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h6b)
                    g = gate(h2, h3, h6b, h4, h8)
                    key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6b + g + h8)
                    aad = b'D6ENV\x00' + h4 + hex5 + sha_diag
                    tried += 1
                    if tag_of(key, nonce12, ct, aad) == tag:
                        hits += 1
                        print('*** HIT', h6n, h2n, h4n, h3n, nn)
                        print(gcm_decrypt(key, nonce12, ct, tag, aad))
print('tried', tried, 'hits', hits)
