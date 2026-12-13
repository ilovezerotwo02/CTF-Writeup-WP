"""D6SE1（pool.snapshot/envelope.d6o1）可能的封存格式 —— 用 keytab 槽做 GCM 暴力。

布局候选：D6SE1(5) 之后 [salt|nonce|ct|tag] 的多种切分。
key 候选：8 个 keytab 槽、session.key、sha256 派生、域分隔派生。
"""
import hashlib
import itertools
import struct
import sys
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')
from aesgcm import gcm_decrypt

SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()
A = r'.tmp\apk'
zf = zipfile.ZipFile(A + r'\assets\pool.snapshot')
env = zf.read('envelope.d6o1')
print('D6SE1 len=%d' % len(env))

blob = open('.tmp/legacy_blob.bin', 'rb').read()
NAMES = ['D6-KEYTAB v3', 'session.key[0]', 'session.key[1]', 'nightly:2f9a',
         'relay.slot', 'envelope.sealed', 'channel.hkdf', 'legacy.mode=off']
KT, pos = {}, 0
for nm in NAMES:
    pos += len(nm)
    KT[nm] = bytes.fromhex(blob[pos + 1:pos + 65].decode())
    pos += 66
SKEY = bytes.fromhex(zf.read('session.key').strip().decode())
M_out = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044')
M_in = open('.tmp/Minner.bin', 'rb').read()

RAW = dict(KT)
RAW['session.key'] = SKEY
RAW['M_outer'] = M_out
RAW['M_inner'] = M_in

BODY = env[5:]
n = len(BODY)
print('body len=%d head=%s' % (n, BODY[:24].hex()))

DOMAINS = [b'', b'D6SEAL', b'D6SEAL\x00', b'envelope.sealed', b'envelope.sealed\x00',
           b'D6-ENVELOPE\x00', b'DIAL6-SEAL\x00', b'D6SE1', b'D6SE1\x00']

keys = {}
for nm, v in RAW.items():
    keys[nm] = v
    keys['sha:' + nm] = SHA(v)
    for d in DOMAINS:
        if d:
            keys['sha(%r+%s)' % (d, nm)] = SHA(d + v)

tried = hits = 0
for kn, k in list(keys.items()):
    if len(k) != 32:
        continue
    for ctoff, ctlen in [(5 + 12 + 16, n - 12 - 16), (5 + 16 + 16, n - 16 - 16),
                         (5 + 28, n - 28 - 16), (5 + 32, n - 32 - 16)]:
        if ctlen <= 0:
            continue
        for koff in [5, 5 + 16, 5 + 28, 5 + 12, 5 + 32, 5 + 48]:
            if koff + 12 > n:
                continue
            nonce = env[koff:koff + 12]
            for toff in [n - 16, 5 + 16, 5 + 28]:
                if toff < 0 or toff + 16 > n:
                    continue
                tag = env[toff:toff + 16]
                body = env[ctoff:ctoff + ctlen]
                for aad in [b'', b'D6SE1', b'D6SE1\x00', b'D6SEAL\x00', b'D6ENV\x00',
                            env[:5], env[:33], env[:5] + nonce]:
                    tried += 1
                    pt = gcm_decrypt(k, nonce, body, tag, aad)
                    if pt is not None:
                        hits += 1
                        print('*** HIT key=%s ctoff=%d ctlen=%d nonceoff=%d tagoff=%d aad=%r'
                              % (kn, ctoff, ctlen, koff, toff, aad), flush=True)
                        print(repr(pt), flush=True)
print('tried=%d hits=%d' % (tried, hits))
