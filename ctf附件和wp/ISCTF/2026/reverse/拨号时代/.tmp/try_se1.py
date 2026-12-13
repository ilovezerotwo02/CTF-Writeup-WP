"""D6SE1 外层尝试：用 session.key 解 envelope.d6o1 的 GCM（多种字段排列 × 多种 key/AAD）。"""
import hashlib
import io
import itertools
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import aesgcm

APK = os.path.join(HERE, 'apk', 'assets')
z = zipfile.ZipFile(io.BytesIO(open(os.path.join(APK, 'pool.snapshot'), 'rb').read()))
env = z.read('envelope.d6o1')
sk = bytes.fromhex(z.read('session.key').decode().strip())
DT = open(os.path.join(APK, 'diagnostic_trace.bin'), 'rb').read()
FW = open(os.path.join(APK, 'dsp_handler.bin'), 'rb').read()
SD = open(os.path.join(APK, 'backup_session.bin'), 'rb').read()
SHA = lambda b: hashlib.sha256(b).digest()

body = env[5:]
print('env', len(env), 'body', len(body), 'session.key', sk.hex())

keys = {
    'session.key': sk,
    'sha(sk)': SHA(sk),
    'sha(sk+magic)': SHA(sk + env[:5]),
    'sha(fw)': SHA(FW),
    'sha(dt)': SHA(DT),
    'sha(sd)': SHA(SD),
    'sha(pool)': SHA(open(os.path.join(APK, 'pool.snapshot'), 'rb').read()),
}
aads = {
    'empty': b'',
    'magic': env[:5],
    'd6se': b'D6SE1',
    'd6env': b'D6ENV\x00',
    'd6o1': b'D6O1',
    'sha(dt)': SHA(DT),
    'sha(fw)': SHA(FW),
}

layouts = []
# 非ce12 tag16 ct | ct tag16 （两种 tag 位置）
for nlen, tlen in ((12, 16), (16, 12)):
    for tagfirst in (True, False):
        hdr = nlen + tlen
        if len(body) <= hdr:
            continue
        nonce = body[:nlen]
        if tagfirst:
            tag = body[nlen:nlen + tlen]
            ct = body[hdr:]
        else:
            ct = body[nlen:len(body) - tlen]
            tag = body[len(body) - tlen:]
        layouts.append(('%s n%d t%d tagfirst=%s' % ('AB', nlen, tlen, tagfirst), nonce, tag, ct))

hits = 0
for lname, nonce, tag, ct in layouts:
    for kn, k in keys.items():
        for an, aad in aads.items():
            try:
                pt = aesgcm.gcm_decrypt(k, nonce, aad, ct + tag)
            except Exception:
                continue
            if not pt:
                continue
            hits += 1
            print('HIT', lname, kn, an, pt[:80])
print('layouts', len(layouts), 'hits', hits)
