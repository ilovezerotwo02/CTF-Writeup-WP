import sys, os, struct, hashlib, itertools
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
ARMED = bytes.fromhex('1f11f0fd5ecfc355784f1c5360c80337046d7c14ff36031cc4b234f5b82f4ccf')
PRIV = open(os.path.join(D, 'priv.der'), 'rb').read()
SHA_PRIV = hashlib.sha256(PRIV).digest()
rsalen = struct.unpack_from('<H', contents, 4)[0]; p = 6 + rsalen
NONCE12 = contents[p:p+12]
gl = struct.unpack_from('<H', contents, p+12)[0]
body = contents[p+14:p+14+gl]; TG = body[-16:]; CT = body[:-16]

cap0 = bsess[12:28]; hint0 = bsess[28:44]
tl, sl = struct.unpack_from('<2I', bsess, 12+32)
trace = bsess[52:52+tl]; sess = bsess[52+tl:52+tl+sl]
n32 = sess[16:48]
SESSKEY = open(os.path.join(D, 'apk', 'assets', 'pool.snapshot'), 'rb').read()  # zip; use raw file
# extract pool.snapshot members via zipfile? it's inside apk assets already extracted
import zipfile
pool = {}
with zipfile.ZipFile(os.path.join(D, 'apk', 'assets', 'pool.snapshot')) as z:
    for n in z.namelist():
        pool[n] = z.read(n)
SESSKEY = bytes.fromhex(pool['session.key'].decode())

KEYS = {
    'M_IN': M_IN, 'M_OUT': M_OUT, 'n32': n32, 'SESSKEY': SESSKEY,
    'SHA_PRIV': SHA_PRIV, 'SHA_DIAG': SHA_DIAG, 'SHA_FW': SHA_FW,
    'sha(trace)': hashlib.sha256(trace).digest(),
    'sha(n32)': hashlib.sha256(n32).digest(),
    'sha(M_IN)': hashlib.sha256(M_IN).digest(),
    'sha(M_OUT)': hashlib.sha256(M_OUT).digest(),
    'sha(SESSKEY)': hashlib.sha256(SESSKEY).digest(),
    'sha(cap0)': hashlib.sha256(cap0).digest(),
    'sha(hint0)': hashlib.sha256(hint0).digest(),
    'upper_sesskey': SESSKEY.upper(),
    'sha(PRIV)': hashlib.sha256(PRIV).digest(),
}
NONCES = {'NONCE12': NONCE12, 'n32[:12]': n32[:12], 'sha(trace)[:12]': hashlib.sha256(trace).digest()[:12],
          'sha(n32)[:12]': hashlib.sha256(n32).digest()[:12], 'zero12': b'\x00'*12,
          'nonce32head': n32[:12], 'sha(cap0)[:12]': hashlib.sha256(cap0).digest()[:12]}
AADS = {'': b'', 'D6ENV': b'D6ENV\x00', 'D6ENV+cap0': b'D6ENV\x00' + cap0,
        'D6ENV+cap0+pack+SHA_DIAG': b'D6ENV\x00' + cap0 + struct.pack('<II', 180, 114) + SHA_DIAG,
        'cap0': cap0, 'D6O1': b'D6O1', 'D6PATCH': b'D6PATCH\x00',
        'D6ENV+n32': b'D6ENV\x00' + n32, 'D6ENV+SHA_DIAG': b'D6ENV\x00' + SHA_DIAG}

tried = 0
for (kn, k), (nn, nv), (an, av) in itertools.product(KEYS.items(), NONCES.items(), AADS.items()):
    tried += 1
    r = gcm_decrypt(k, nv, CT, TG, av)
    if r:
        print('HIT', kn, nn, an, repr(r)); sys.exit(0)
print('tried', tried, 'hits=0')
