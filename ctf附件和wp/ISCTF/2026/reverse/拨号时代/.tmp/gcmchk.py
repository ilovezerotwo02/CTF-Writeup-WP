"""审计 aesgcm.gcm_decrypt：确认真把 AAD 纳入标签校验。"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, '.tmp')

from aesgcm import gcm_decrypt, gcm_encrypt

key = bytes(range(32))
nonce = bytes(range(12))
aad = b'D6ENV\x00' + bytes(16) + bytes(8) + bytes(32)
pt = b'A' * 37

ct, tag = gcm_encrypt(key, nonce, pt, aad) if isinstance(gcm_encrypt(key, nonce, pt, aad), tuple) else (None, None)
print('encrypt returns tuple?', ct is not None)
if ct is None:
    r = gcm_encrypt(key, nonce, pt, aad)
    print('type of encrypt result:', type(r), len(r) if hasattr(r, '__len__') else '')
    ct, tag = r[:-16], r[-16:]

print('ct len=%d tag=%s' % (len(ct), tag.hex()))

# 1) 正确 AAD → 应成功
out = gcm_decrypt(key, nonce, ct, tag, aad)
print('correct aad  ->', 'OK' if out == pt else repr(out))

# 2) 错误 AAD → 必须失败
bad = gcm_decrypt(key, nonce, ct, tag, aad + b'X')
print('wrong aad    ->', 'FAIL(None)' if bad is None else 'LEAK! %r' % bad)

# 3) 空 AAD → 必须失败
bad2 = gcm_decrypt(key, nonce, ct, tag, b'')
print('empty aad    ->', 'FAIL(None)' if bad2 is None else 'LEAK! %r' % bad2)

# 4) 篡改 tag → 必须失败
bad3 = gcm_decrypt(key, nonce, ct, bytes(16), aad)
print('zero tag     ->', 'FAIL(None)' if bad3 is None else 'LEAK! %r' % bad3)

# 5) 篡改 ct → 必须失败
bad4 = gcm_decrypt(key, nonce, bytes([ct[0] ^ 1]) + ct[1:], tag, aad)
print('flipped ct   ->', 'FAIL(None)' if bad4 is None else 'LEAK! %r' % bad4)
