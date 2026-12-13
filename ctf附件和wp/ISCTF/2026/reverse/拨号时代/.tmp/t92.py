"""KEY INSIGHT: Bridge_arm writes gate(zeros) into .bss 0x4e2b0 and sets flag 0x4e2d0.
Gate XORs its 5th argument (hex8) with that .bss block before feeding the shellcode.
So effective hex8 for gate = hex8 ^ gate_zeros, but sha2 uses the ORIGINAL hex8."""
import sys, struct, hashlib, zipfile, itertools, time, json, base64
sys.path.insert(0, '.')
import t23
from aesgcm import AES
from gatetest import gate

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin')
so = apk.read('lib/arm64-v8a/libdial.so')
zpool = zipfile.ZipFile('apk/assets/pool.snapshot')
sesskey_txt = zpool.read('session.key').strip()
der = open('priv.der', 'rb').read()
M32 = 0xffffffff
sha = lambda *a: hashlib.sha256(b''.join(a)).digest()


def parse_arch(arch):
    n = struct.unpack_from('<I', arch, 8)[0]
    off = 12; out = []
    for _ in range(n):
        cid = arch[off:off+16]; hint = arch[off+16:off+32]
        tl, sl = struct.unpack_from('<II', arch, off+32)
        tr = arch[off+40:off+40+tl]; se = arch[off+40+tl:off+40+tl+sl]
        off += 40 + tl + sl
        out.append((cid, hint, tr, se))
    return out


RECS = parse_arch(arch)
cid, hint, tr, se = RECS[0]
pe = struct.unpack_from('<I', se, 96)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(20)]
DOBS = [struct.unpack_from('<IIII', diag, 16 + 16*i) for i in range(4)]
ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28, hex(ret)
M = out40[:32]
trnonce = tr[32:64]; sessnonce = se[16:48]
sha_diag = sha(diag); sha_der = sha(der); fwsha = sha(fw); trsha = sha(tr)
sosha = sha(so)
K_outer = sha(b'DIAL4-ENVELOPE', b'\x00', M, trnonce, fwsha, trsha)
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')

# arm value = gate(all zeros) — verified == classes.sig HMAC key
ARM = gate(bytes(16), bytes(32), bytes(32), bytes(16), bytes(32))
print('ARM', ARM.hex())

# inner D6O1
d6o1 = base64.b64decode(json.loads(open('env_plain.json', 'rb').read())['contents']) if False else None
ENV_JSON = '{"session_id":"95a6d606576a711b476000b3024488aa","operation":180,"sequence":114,"contents":"RDZPMQABsE3XPHkeb3MvYNj5br766Qfe1eYPnlFgJrM4dKZZAptIZUy8xtwxBbeyzmfnq2XXGRD3+Hm2qFPr0zF7+A5yP1zX72mNS65vwE38HH+pWFUAmpH/3hl6ubs4acjnEO0NLbtnoIhCqf6u+qfSJVdHihFJye+6nb/sXQuWg8vHXuDCA+STukrLpLaKPx3DxFHwDYB36KiAHsLWJKYf0RdkDINX38ynH36TWO0FRTrwUSTjgtgtdMpfJ2t92zWVNrYvc1UUcQ+d75NFmlHphK1ObW4IpC34FH79/vG68AqGdotK+qI6/1synTzkKjSq1+29ty/Wv4dGy4boGPfc8HqNMIIKnQLRy93NzbS8gDUAtQpYZv1MIsqnqtShJBi1l+BsuBQDpa1/Pe6mTW/7V4nJ4+qQkW2/giUIZO8YQI42NCHAWjo="}'
d6o1 = base64.b64decode(json.loads(ENV_JSON)['contents'])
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
        self.ST = 0x3040000; self.OUT = 0x3050000; self.IN = 0x3070000
        self.m.wr(self.ST, 16, init)

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, inp); m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000; cpu.X = [0]*32
        cpu.X[0] = 0x93; cpu.X[1] = self.ST; cpu.X[2] = self.IN
        cpu.X[3] = 8; cpu.X[4] = self.OUT
        cpu.X[30] = 0xdead0000; cpu.pc = 0x1010484
        cpu.run(maxsteps=3000000)
        return cpu.X[0] & M32, m.rd(self.OUT, 8).to_bytes(8, 'little')


H6 = {}
for onm, seq in {'phys': OBS, 'rnd': sorted(OBS, key=lambda x: x[0])}.items():
    for inm, init in {'hint': hint, 'zero': bytes(16), 'M0': M[:16], 'sr0': SRAM[:16], 'sr32': SRAM[32:48],
                      'cnt0': sessnonce[:16]}.items():
        s = Sink(init)
        for e in seq:
            s.call(struct.pack('<II', e[0], e[1]))
        for dnm, dseq in {'dphys': DOBS, 'drnd': sorted(DOBS, key=lambda x: x[0])}.items():
            H6['%s_%s_%s' % (onm, inm, dnm)] = b''.join(s.call(struct.pack('<II', e[0], e[1]))[1] for e in dseq)
        H6['%s_%s_state2' % (onm, inm)] = s.m.rd(s.ST, 16).to_bytes(16, 'little') * 2
H6 = {k: v for k, v in H6.items() if len(v) == 32}

H3 = {'M': M, 'K_outer': K_outer, 'sha_der': sha_der, 'sesskey': bytes.fromhex(sesskey_txt.decode()),
      'sha_diag': sha_diag, 'fwsha': fwsha, 'trsha': trsha, 'sessnonce': sessnonce,
      'sram0': SRAM[:32], 'sram16': SRAM[16:48], 'zero32': bytes(32), 'oaep': oaep_pt,
      'ptail': bytes.fromhex('f5d0530466d7a88cd38408452eee7e1ddfd16d9470ed820d4b69dd4ba682b3b4'),
      'sosha': sosha, 'shaM': sha(M), 'shaK': sha(K_outer), 'ARM': ARM}
H2 = {'hint': hint, 'cid': cid, 'M0': M[:16], 'zero': bytes(16), 'sram32': SRAM[32:48]}
H4 = {'cid': cid, 'hint': hint, 'zero': bytes(16), 'sram32': SRAM[32:48], 'M0': M[:16]}
NON = {'trnonce': trnonce, 'sessnonce': sessnonce, 'M': M, 'sha_diag': sha_diag}
H5S = {'op180seq114': struct.pack('<II', 180, 114), 'op199seq114': struct.pack('<II', 199, 114)}

R = 0xE1 << 120
def gmul(x, y):
    z = 0; v = y
    for i2 in range(127, -1, -1):
        if (x >> i2) & 1:
            z ^= v
        v = (v >> 1) ^ R if v & 1 else v >> 1
    return z
def blocks(b):
    b = b + b'\x00' * ((-len(b)) % 16)
    return [int.from_bytes(b[i2:i2+16], 'big') for i2 in range(0, len(b), 16)]
def tag_ok(key, nonce, ct, tag, aad):
    a = AES(key)
    h = int.from_bytes(a.encrypt_block(bytes(16)), 'big')
    y = 0
    for blk in blocks(aad) + blocks(ct):
        y = gmul(y ^ blk, h)
    y = gmul(y ^ (((len(aad) * 8) << 64) | (len(ct) * 8)), h)
    ek = int.from_bytes(a.encrypt_block(nonce + b'\x00\x00\x00\x01'), 'big')
    return (y ^ ek).to_bytes(16, 'big') == tag


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


t0 = time.time(); tried = hits = 0
for h6n, h6 in H6.items():
    for h3n, h3 in H3.items():
        if len(h3) != 32:
            continue
        for h2n, h2 in H2.items():
            for h4n, h4 in H4.items():
                for non_n, non in NON.items():
                    h8 = sha(b'D6PATCH\x00', non, sha_der, h2, h6)
                    for g8n, g8 in (('raw', h8), ('xARM', xor(h8, ARM))):
                        g = gate(h2, h3, h6, h4, g8)
                        key = sha(b'DIAL6-OUTER\x00', oaep_pt, h2, h3, sha_diag, h6, g, h8)
                        for h5n, h5 in H5S.items():
                            aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                            tried += 1
                            if tag_ok(key, nonce12, ct, tag, aad):
                                hits += 1
                                print('HIT', h6n, h3n, h2n, h4n, non_n, g8n, h5n)
print('tried', tried, 'hits', hits, '%.1fs' % (time.time() - t0))
