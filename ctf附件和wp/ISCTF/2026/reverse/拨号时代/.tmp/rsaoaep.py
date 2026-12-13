"""纯标准库 RSA-OAEP(SHA-256) 解密 + D6O1 信封解析。"""
import hashlib
import struct
import sys


def _int(b):
    return int.from_bytes(b, 'big')


def parse_pkcs8(der):
    # PKCS#8 PrivateKeyInfo -> RSAPrivateKey
    from_ = der
    i = 0

    def tlv(b, i):
        tag = b[i]
        i += 1
        ln = b[i]
        i += 1
        if ln & 0x80:
            k = ln & 0x7f
            ln = _int(b[i:i + k])
            i += k
        return tag, b[i:i + ln], i + ln

    tag, body, _ = tlv(from_, 0)          # SEQUENCE PrivateKeyInfo
    i = 0
    tag, ver, i = tlv(body, i)            # INTEGER 0
    tag, algid, i = tlv(body, i)          # SEQUENCE AlgorithmIdentifier
    tag, octets, i = tlv(body, i)         # OCTET STRING -> RSAPrivateKey
    j = 0
    tag, seq, j = tlv(octets, j)          # SEQUENCE
    k = 0
    vals = []
    while k < len(seq):
        tag, v, k = tlv(seq, k)
        vals.append(v)
    # version, n, e, d, p, q, dp, dq, qinv
    version = _int(vals[0])
    n, e, d = _int(vals[1]), _int(vals[2]), _int(vals[3])
    return dict(ver=version, n=n, e=e, d=d,
                p=_int(vals[4]), q=_int(vals[5]))


def mgf1(seed, length, h=hashlib.sha256):
    out = b''
    c = 0
    while len(out) < length:
        out += h(seed + c.to_bytes(4, 'big')).digest()
        c += 1
    return out[:length]


def oaep_decrypt(key, ct, label=b''):
    n, d = key['n'], key['d']
    k = (n.bit_length() + 7) // 8
    c = _int(ct)
    m = pow(c, d, n)
    em = m.to_bytes(k, 'big')
    hlen = 32
    if em[0] != 0:
        raise ValueError('bad leading byte')
    masked_seed = em[1:1 + hlen]
    masked_db = em[1 + hlen:]
    seed = bytes(a ^ b for a, b in zip(masked_seed, mgf1(masked_db, hlen)))
    db = bytes(a ^ b for a, b in zip(masked_db, mgf1(seed, len(masked_db))))
    lhash = hashlib.sha256(label).digest()
    if db[:hlen] != lhash:
        raise ValueError('label hash mismatch')
    rest = db[hlen:]
    idx = rest.find(b'\x01')
    if idx < 0:
        raise ValueError('no 0x01 separator')
    if any(rest[:idx]):
        raise ValueError('nonzero padding')
    return rest[idx + 1:]


def envelope(buf):
    if buf[:4] != b'D6O1':
        raise ValueError('magic ' + repr(buf[:4]))
    rl = struct.unpack_from('<H', buf, 4)[0]
    rsa_ct = buf[6:6 + rl]
    o = 6 + rl
    nonce = buf[o:o + 12]
    gl = struct.unpack_from('<H', buf, o + 12)[0]
    gcm_ct = buf[o + 14:o + 14 + gl]
    return dict(rsa_ct=rsa_ct, nonce=nonce, gcm_ct=gcm_ct)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    key = parse_pkcs8(open(r'.tmp\priv.der', 'rb').read())
    print('n bits =', key['n'].bit_length(), 'e =', key['e'])
    env = envelope(open(r'.tmp\contents0.bin', 'rb').read())
    M = oaep_decrypt(key, env['rsa_ct'])
    print('M =', M.hex(), 'len =', len(M))
    open(r'.tmp\M0.bin', 'wb').write(M)
