"""D6SE1 封存信封：用 keytab 的 envelope.sealed 槽解。

依据：libdial.so 的 .rodata 0x6f0d 就是 "D6SE1"，被 sub_14C6C（keytab 初始化器）
引用并写入 keytab 巨块；keytab 里同时有 envelope.sealed / envelope.pending 两个槽。
→ 真正的信封是 D6SE1 那条（在 pool.snapshot/envelope.d6o1 与 keytab 巨块尾部都有）。
"""
import hashlib
import itertools
import struct
import sys
import zipfile

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

from aesgcm import gcm_decrypt

A = r'.tmp\apk'
SHA = lambda *p: hashlib.sha256(b''.join(p)).digest()

env = zipfile.ZipFile(A + r'\assets\pool.snapshot').read('envelope.d6o1')
blob = open('.tmp/legacy_blob.bin', 'rb').read()
print('envelope.d6o1 %d bytes' % len(env))
print(env.hex())

KEYTAB = {
    'D6-KEYTAB v3': '8b45160c2310431f1b1c3af415c05dcda32bbbe620126f3e03a7ad01c79de88c',
    'session.key[0]': '000ef4f563279fce6d49e4cbe7119ac544ee570443fca5f7243f1e2cdf798ff7',
    'session.key[1]': '8bec112b7066dc34e0134d12184d22c6668bed076352030bb625ee39b3605f7a',
    'nightly:2f9a': 'f0ed30c953477cb960de703728cb07aa657567fd28a59e71bb151002f5107633',
    'relay.slot': '9d62e8f496f3be651f58e452520d6ba7b07d6b365bcba912c536ff695430ed72',
    'envelope.sealed': '07907506a110ac8b765c03415cd2d031e28bc051fae6ddad0fd0fa8a29cf8014',
    'channel.hkdf': '109b162ea87fdf061b199778daf4c68c0fe8ee305326dce515c8da5cf6dfb528',
    'legacy.mode=off': 'dffeeeb2d79c42aa6b919dbaf7e00c7f6f7597d684253e1117f393722a9cfbec',
}
SKEY = bytes.fromhex(zipfile.ZipFile(A + r'\assets\pool.snapshot').read('session.key').strip().decode())

# 候选 key：8 个 keytab 槽 + session.key + 各种 sha 派生
KEYS = {k: bytes.fromhex(v) for k, v in KEYTAB.items()}
KEYS['session.key'] = SKEY
for k, v in list(KEYS.items()):
    KEYS[k + '^sha'] = SHA(v)
    KEYS[k + '^hexascii'] = hashlib.sha256(v.hex().encode()).digest()

body = env[5:]          # 跳过 "D6SE1"
print('\nbody %d bytes' % len(body))

# 各种切分：ident16 / nonce12 / tag16 / ct
splits = []
for pre in (0, 16):                       # 是否有 16B ident 前置
    for nlen in (12, 16):
        for order in ('n_t_c', 'n_c_t', 't_n_c'):
            rest = body[pre:]
            if len(rest) < nlen + 16:
                continue
            splits.append((pre, nlen, order))

tried = hits = 0
for keyname, key in KEYS.items():
    if len(key) != 32:
        continue
    for pre, nlen, order in splits:
        rest = body[pre:]
        ident = body[:pre] if pre else b''
        if order == 'n_t_c':
            nonce = rest[:nlen]
            tag = rest[nlen:nlen + 16]
            ct = rest[nlen + 16:]
        elif order == 'n_c_t':
            nonce = rest[:nlen]
            cl = struct.unpack_from('<H', rest, nlen)[0]
            ct = rest[nlen + 2:nlen + 2 + cl]
            tag = rest[nlen + 2 + cl:nlen + 2 + cl + 16]
        else:
            tag = rest[:16]
            nonce = rest[16:16 + nlen]
            ct = rest[16 + nlen:]
        if len(nonce) == 0 or len(ct) == 0:
            continue
        for aad in (b'', b'D6SE1', ident, b'D6ENV\x00' + ident,
                    b'D6SE1' + ident, env[:21], env[:5]):
            tried += 1
            pt = gcm_decrypt(key, nonce, ct, tag, aad)
            if pt is not None:
                hits += 1
                print('*** HIT key=%s pre=%d nlen=%d order=%s aad=%r'
                      % (keyname, pre, nlen, order, aad))
                print(repr(pt))
print('tried=%d hits=%d' % (tried, hits))
