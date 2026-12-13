import sys, os, struct, hashlib, itertools, zipfile
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from aesgcm import gcm_decrypt

def rd(p):
    return open(os.path.join(D, 'apk', 'assets', p), 'rb').read()

bsess = rd('backup_session.bin'); diag = rd('diagnostic_trace.bin'); fw = rd('dsp_handler.bin')
contents = open(os.path.join(D, 'contents0.bin'), 'rb').read()
SHA_DIAG = hashlib.sha256(diag).digest(); SHA_FW = hashlib.sha256(fw).digest()
M_OUT = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_IN = open(os.path.join(D, 'Minner.bin'), 'rb').read()
PRIV = open(os.path.join(D, 'priv.der'), 'rb').read()
SHA_PRIV = hashlib.sha256(PRIV).digest()
with zipfile.ZipFile(os.path.join(D, 'apk', 'assets', 'pool.snapshot')) as z:
    pool = {n: z.read(n) for n in z.namelist()}
SESSKEY = bytes.fromhex(pool['session.key'].decode())
D6SE1 = pool['envelope.d6o1']

rsalen = struct.unpack_from('<H', contents, 4)[0]; p = 6 + rsalen
NONCE12 = contents[p:p+12]
gl = struct.unpack_from('<H', contents, p+12)[0]
body = contents[p+14:p+14+gl]
TG = body[-16:]; CT = body[:-16]
TG2, CT2 = body[:16], body[16:]     # swapped interpretation

cap0 = bsess[12:28]; hint0 = bsess[28:44]
tl, sl = struct.unpack_from('<2I', bsess, 12+32)
trace = bsess[52:52+tl]; sess = bsess[52+tl:52+tl+sl]
n32 = sess[16:48]
hold = diag[16:16+64]
hold8 = b''.join(struct.pack('<II', *struct.unpack_from('<I', hold, 16*i)[0:1] + (struct.unpack_from('<I', hold, 16*i+4)[0],)) for i in range(4))
obs_off = struct.unpack_from('<I', trace, 28)[0]
import chain_all
tr = chain_all.parse_trace(trace)
obs8 = b''.join(struct.pack('<II', r['rnd'], r['stim']) for r in sorted(tr['obs'], key=lambda x: x['rnd']))
cals8 = b''.join(struct.pack('<II', c['rnd'], c['known']) for c in sorted(tr['cals'], key=lambda x: x['rnd']))

KEYS_RAW = {
    'M_IN': M_IN, 'M_OUT': M_OUT, 'n32': n32, 'SESSKEY': SESSKEY,
    'SHA_PRIV': SHA_PRIV, 'SHA_DIAG': SHA_DIAG, 'SHA_FW': SHA_FW,
    'sha(trace)': hashlib.sha256(trace).digest(),
    'sha(bsess)': hashlib.sha256(bsess).digest(),
    'hold8': hold8, 'obs8[:32]': obs8[:32], 'cals8[:32]': cals8[:32],
    'M_IN^SESSKEY': bytes(a ^ b for a, b in zip(M_IN, SESSKEY)),
    'M_IN^SHA_PRIV': bytes(a ^ b for a, b in zip(M_IN, SHA_PRIV)),
    'M_IN^n32': bytes(a ^ b for a, b in zip(M_IN, n32)),
    'sha(M_IN+SESSKEY)': hashlib.sha256(M_IN + SESSKEY).digest(),
    'sha(SESSKEY+M_IN)': hashlib.sha256(SESSKEY + M_IN).digest(),
    'sha(M_IN+n32)': hashlib.sha256(M_IN + n32).digest(),
    'sha(n32+M_IN)': hashlib.sha256(n32 + M_IN).digest(),
    'sha(M_IN+cap0)': hashlib.sha256(M_IN + cap0).digest(),
    'sha(cap0+M_IN)': hashlib.sha256(cap0 + M_IN).digest(),
    'sha(diag+M_IN)': hashlib.sha256(diag + M_IN).digest(),
    'sha(D6O1+M_IN)': hashlib.sha256(b'D6O1' + M_IN).digest(),
    'sha(DIAL6+M_IN)': hashlib.sha256(b'DIAL6-OUTER\x00' + M_IN).digest(),
    'sha(DIAL4+M_IN)': hashlib.sha256(b'DIAL4-ENVELOPE\x00' + M_IN).digest(),
    'sha(D6SE1+M_IN)': hashlib.sha256(b'D6SE1' + M_IN).digest(),
}
KEYS_RAW = {k: v for k, v in KEYS_RAW.items() if len(v) == 32}

NONCES = {
    'NONCE12': NONCE12, 'n32[:12]': n32[:12], 'sha(trace)[:12]': hashlib.sha256(trace).digest()[:12],
    'sha(n32)[:12]': hashlib.sha256(n32).digest()[:12], 'zero12': b'\x00'*12,
    'sha(M_IN)[:12]': hashlib.sha256(M_IN).digest()[:12], 'cap0[:12]': cap0[:12],
    'sha(cap0)[:12]': hashlib.sha256(cap0).digest()[:12], 'D6SE1nonce': D6SE1[8:20],
}

P8 = struct.pack('<II', 180, 114)
AADS = {
    'empty': b'', 'D6ENV': b'D6ENV\x00', 'D6O1': b'D6O1', 'D6SE1': b'D6SE1',
    'D6ENV+cap0': b'D6ENV\x00' + cap0,
    'D6ENV+cap0+P8+SHA_DIAG': b'D6ENV\x00' + cap0 + P8 + SHA_DIAG,
    'D6ENV+n32+P8+SHA_DIAG': b'D6ENV\x00' + n32 + P8 + SHA_DIAG,
    'D6ENV+hint0+P8+SHA_DIAG': b'D6ENV\x00' + hint0 + P8 + SHA_DIAG,
    'D6ENV+P8+cap0+SHA_DIAG': b'D6ENV\x00' + P8 + cap0 + SHA_DIAG,
    'D6ENV+SHA_DIAG': b'D6ENV\x00' + SHA_DIAG,
    'cap0': cap0, 'hint0': hint0, 'P8': P8, 'D6PATCH': b'D6PATCH\x00',
    'D6ENV+cap0+P8': b'D6ENV\x00' + cap0 + P8,
    'D6ENV+cap0+P8+SHA_DIAG+sha(trace)': b'D6ENV\x00' + cap0 + P8 + SHA_DIAG + hashlib.sha256(trace).digest(),
}

tried = 0
for (kn, k), (nn, nv), (an, av) in itertools.product(KEYS_RAW.items(), NONCES.items(), AADS.items()):
    for tag, ct in ((TG, CT), (TG2, CT2)):
        tried += 1
        r = gcm_decrypt(k, nv, ct, tag, av)
        if r:
            print('HIT', kn, nn, an, 'swap' if tag is TG2 else '', repr(r)); sys.exit(0)
print('tried', tried, 'hits=0  (raw-key sweep)')
