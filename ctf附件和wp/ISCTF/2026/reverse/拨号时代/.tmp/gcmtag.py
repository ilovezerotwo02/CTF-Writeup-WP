"""Fast GCM tag-only check (uses aesgcm's AES.encrypt_block)."""
from aesgcm import AES, gcm_encrypt, gcm_decrypt

R = 0xE1 << 120


def gmul(x, y):
    z = 0
    v = y
    for i in range(127, -1, -1):
        if (x >> i) & 1:
            z ^= v
        if v & 1:
            v = (v >> 1) ^ R
        else:
            v >>= 1
    return z


def _blocks(b):
    out = []
    for i in range(0, len(b), 16):
        c = b[i:i + 16]
        if len(c) < 16:
            c = c + b'\x00' * (16 - len(c))
        out.append(int.from_bytes(c, 'big'))
    return out


def ghash(h, aad, ct):
    y = 0
    for blk in _blocks(aad) + _blocks(ct):
        y = gmul(y ^ blk, h)
    lb = (len(aad) * 8) << 64 | (len(ct) * 8)
    y = gmul(y ^ lb, h)
    return y


def tag_of(key, nonce, ct, aad):
    aes = AES(key)
    h = int.from_bytes(aes.encrypt_block(bytes(16)), 'big')
    j0 = nonce + b'\x00\x00\x00\x01'
    ek = int.from_bytes(aes.encrypt_block(j0), 'big')
    return (ghash(h, aad, ct) ^ ek).to_bytes(16, 'big')


if __name__ == '__main__':
    key = bytes(range(32))
    nonce = bytes(range(12))
    pt = b'hello world this is a test of gcm!!!'
    aad = b'some aad here'
    ct, tag = gcm_encrypt(key, nonce, pt, aad)
    mine = tag_of(key, nonce, ct, aad)
    print('ref', tag.hex(), 'mine', mine.hex(), 'OK' if tag == mine else 'BAD')
