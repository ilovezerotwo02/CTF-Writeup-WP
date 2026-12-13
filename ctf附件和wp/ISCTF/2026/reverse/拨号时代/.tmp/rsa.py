import hashlib


def parse_der(b, i=0):
    tag = b[i]
    i += 1
    l = b[i]
    i += 1
    if l & 0x80:
        n = l & 0x7f
        l = int.from_bytes(b[i:i + n], 'big')
        i += n
    return tag, b[i:i + l], i + l


def der_int(b, i=0):
    t, v, j = parse_der(b, i)
    assert t == 0x02
    return int.from_bytes(v, 'big'), j


def load_key(der):
    t, seq, _ = parse_der(der, 0)
    assert t == 0x30
    _, j = der_int(seq, 0)             # version
    t, alg, j = parse_der(seq, j)      # AlgorithmIdentifier
    t, oct, j = parse_der(seq, j)      # OCTET STRING
    assert t == 0x04
    t, rsa, _ = parse_der(oct, 0)      # RSAPrivateKey
    assert t == 0x30
    vals = []
    k = 0
    for _ in range(9):
        v, k = der_int(rsa, k)
        vals.append(v)
    n, e, d, p, q, dp, dq, qinv = vals[1:9]
    return {'n': n, 'e': e, 'd': d, 'p': p, 'q': q, 'dp': dp, 'dq': dq, 'qinv': qinv}


def mgf1(seed, length, hashfn=hashlib.sha256):
    out = b''
    c = 0
    while len(out) < length:
        out += hashfn(seed + c.to_bytes(4, 'big')).digest()
        c += 1
    return out[:length]


def oaep_decrypt(key, ct, label=b'', hashfn=hashlib.sha256):
    k = (key['n'].bit_length() + 7) // 8
    assert len(ct) == k, (len(ct), k)
    c = int.from_bytes(ct, 'big')
    m = pow(c, key['d'], key['n']).to_bytes(k, 'big')
    hlen = hashfn().digest_size
    y = m[0]
    maskedSeed = m[1:1 + hlen]
    maskedDB = m[1 + hlen:]
    seedMask = mgf1(maskedDB, hlen, hashfn)
    seed = bytes(a ^ b for a, b in zip(maskedSeed, seedMask))
    dbMask = mgf1(seed, k - hlen - 1, hashfn)
    db = bytes(a ^ b for a, b in zip(maskedDB, dbMask))
    lhash = hashfn(label).digest()
    assert db[:hlen] == lhash, 'label hash mismatch'
    rest = db[hlen:]
    idx = rest.index(0x01)
    assert all(x == 0 for x in rest[:idx])
    return rest[idx + 1:], y


if __name__ == '__main__':
    der = open('priv.der', 'rb').read()
    key = load_key(der)
    print('n bits', key['n'].bit_length(), 'e', key['e'])
    ct = open('rsa_ct.bin', 'rb').read()
    print('ct len', len(ct))
    pt, y = oaep_decrypt(key, ct)
    print('y', y)
    print('pt len', len(pt))
    print('pt', pt.hex())
    open('oaep_pt.bin', 'wb').write(pt)
