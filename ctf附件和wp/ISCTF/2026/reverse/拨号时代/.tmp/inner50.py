import sys, os, struct, hashlib, itertools
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import gatelib, segchain, chain_all
from aesgcm import gcm_decrypt
from model93 import samp93

def rd(p):
    return open(os.path.join(D, 'apk', 'assets', p), 'rb').read()

bsess = rd('backup_session.bin'); diag = rd('diagnostic_trace.bin'); fw = rd('dsp_handler.bin')
contents = open(os.path.join(D, 'contents0.bin'), 'rb').read()
SHA_DIAG = hashlib.sha256(diag).digest()
SHA_FW = hashlib.sha256(fw).digest()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open(os.path.join(D, 'Minner.bin'), 'rb').read()
ARMED = bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
SHA_PRIV = hashlib.sha256(open(os.path.join(D, 'priv.der'), 'rb').read()).digest()
rsalen = struct.unpack_from('<H', contents, 4)[0]; p = 6 + rsalen
NONCE12 = contents[p:p+12]
gl = struct.unpack_from('<H', contents, p+12)[0]
body = contents[p+14:p+14+gl]; TG = body[-16:]; CT = body[:-16]

cap0 = bsess[12:28]; hint0 = bsess[28:44]
tl, sl = struct.unpack_from('<2I', bsess, 12+32)
trace = bsess[52:52+tl]; sess = bsess[52+tl:52+tl+sl]
n32 = sess[16:48]
tr = chain_all.parse_trace(trace)
obs = sorted(tr['obs'], key=lambda x: x['rnd'])
hold = sorted(segchain.parse_hold(os.path.join(D, 'apk', 'assets', 'diagnostic_trace.bin'))[3], key=lambda x: x['rnd'])

st = [struct.unpack('<I', hint0[i:i+4])[0] for i in (0, 4, 8, 12)]
states = []
cur = list(st)
for row in obs:
    sm, cur = samp93(row['rnd'], row['stim'], cur)
    states.append(bytes(b''.join(struct.pack('<I', v) for v in cur)))
st20 = states[-1]
print('st20 (verify CHAIN16)', st20.hex(), st20.hex() == 'bab05d89e4bbc18ca204bd616724f8ef')
for row in hold:
    sm, cur = samp93(row['rnd'], row['stim'], cur)
    states.append(bytes(b''.join(struct.pack('<I', v) for v in cur)))
print('st24', states[-1].hex())
st4 = [struct.unpack('<I', hint0[i:i+4])[0] for i in (0, 4, 8, 12)]

obs8 = b''.join(struct.pack('<II', r['rnd'], r['stim']) for r in obs)
hold8 = b''.join(struct.pack('<II', r['rnd'], r['stim']) for r in hold)
obs_pack = b''.join(struct.pack('<IIIHH', r['rnd'], r['stim'], r['port'], r['cap'], r['w']) for r in obs)

# ---- S16 pool: every chain state + hint ----
S16 = list(dict.fromkeys(states + [hint0]))

# ---- COL (hex6, must be 32B) pool ----
COL = []
for blob in (obs8, obs8 + hold8, hold8, obs_pack):
    COL.append(blob[:32])
    COL.append(blob[-32:])
    COL.append(hashlib.sha256(blob).digest())
COL += [M_OUT, M_IN, n32, hashlib.sha256(trace).digest(), SHA_DIAG, SHA_FW, SHA_PRIV]
COL = [c for c in dict.fromkeys(COL) if len(c) == 32]
print('S16', len(S16), 'COL', len(COL))

CAPS = list(dict.fromkeys([cap0, trace[64:80], n32[:16], hashlib.sha256(trace).digest()[:16]]))
PACKS = [struct.pack('<II', 180, 114), struct.pack('<II', 199, 114),
         struct.pack('>II', 180, 114), struct.pack('<Q', (114 << 32) | 180),
         struct.pack('<Q', (180 << 32) | 114), b'\x00' * 8, b'\x00' * 8]

def try_one(s16, m32, col, c16, p8, a5mode):
    patch = hashlib.sha256(b'D6PATCH\x00' + n32 + SHA_PRIV + s16 + col).digest()
    a5 = bytes(a ^ b for a, b in zip(patch, ARMED)) if a5mode == 0 else patch
    g = gatelib.gate(s16, m32, col, c16, a5)
    key = hashlib.sha256(b'DIAL6-OUTER\x00' + M_IN + s16 + m32 + SHA_DIAG + col + g + patch).digest()
    aad = b'D6ENV\x00' + c16 + p8 + SHA_DIAG
    return gcm_decrypt(key, NONCE12, CT, TG, aad)

tried = 0
for s16, m32, col, c16, p8, a5 in itertools.product(S16, [M_OUT, M_IN], COL, CAPS, PACKS, (0, 1)):
    tried += 1
    r = try_one(s16, m32, col, c16, p8, a5)
    if r:
        print('HIT', s16.hex(), m32.hex()[:8], col.hex()[:8], c16.hex()[:8], p8.hex(), a5)
        print(repr(r)); sys.exit(0)
print('tried', tried, 'hits=0')
