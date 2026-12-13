"""严格校验 RSA-OAEP 解出的 M 是否真的是那条 32 字节消息（防静默返回垃圾）。"""
import hashlib
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, '.tmp')

from rsaoaep import parse_pkcs8, mgf1, oaep_decrypt

der = open('.tmp/priv.der', 'rb').read()
key = parse_pkcs8(der)
n, e, d = key['n'], key['e'], key['d']
print('n bits = %d, e = %d' % (n.bit_length(), e))

env = open('.tmp/contents0.bin', 'rb').read()
assert env[:4] == b'D6O1'
rl = struct.unpack_from('<H', env, 4)[0]
ct = env[6:6 + rl]
print('rsa ct len = %d' % len(ct))

c = int.from_bytes(ct, 'big')
m = pow(c, d, n)
em = m.to_bytes(256, 'big')

# RFC 8017 EME-OAEP 解码，逐项断言
print('EM head byte = 0x%02x (must be 0x00)' % em[0])
masked_seed = em[1:33]
masked_db = em[33:]
seed = bytes(a ^ b for a, b in zip(masked_seed, mgf1(masked_db, 32)))
db = bytes(a ^ b for a, b in zip(masked_db, mgf1(seed, len(masked_db))))
lhash = hashlib.sha256(b'').digest()
print('lHash match   = %s' % (db[:32] == lhash))
print('lHash got     = %s' % db[:32].hex())
print('lHash want    = %s' % lhash.hex())
rest = db[32:]
z = rest.find(b'\x01')
print('DB 首字节(期望 0x00) = 0x%02x' % rest[0] if rest else 'empty')
print('0x01 位置 = %d, 其后长度 = %d' % (z, len(rest) - z - 1))
msg = rest[z + 1:]
print('MSG = %s' % msg.hex())
print('MSG len = %d' % len(msg))
print('MSG ascii? %r' % (msg if all(32 <= b < 127 for b in msg) else None))

# 反证：重新编码一次，确认能还原 c
def oaep_encode(message, seed_bytes):
    lh = hashlib.sha256(b'').digest()
    ps = b'\x00' * (256 - 33 - len(message) - 32 - 1 - 1)
    db = lh + ps + b'\x01' + message
    dbm = bytes(a ^ b for a, b in zip(db, mgf1(seed_bytes, len(db))))
    sm = bytes(a ^ b for a, b in zip(seed_bytes, mgf1(dbm, 32)))
    return b'\x00' + sm + dbm

re_em = oaep_encode(msg, seed)
print('re-encode round-trip = %s' % (int.from_bytes(re_em, 'big') == m))
