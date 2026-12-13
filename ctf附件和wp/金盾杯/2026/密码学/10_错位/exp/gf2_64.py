"""GF(2^64) = F2[t]/(t^64+t^4+t^3+t+1)"""

MOD = (1 << 64) | (1 << 4) | (1 << 3) | (1 << 1) | 1  # 0x1B
MASK = (1 << 64) - 1


def gmul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a >> 64:
            a ^= MOD
    return r & MASK


def gsq(a):
    return gmul(a, a)


def gpow(a, e):
    r = 1
    while e:
        if e & 1:
            r = gmul(r, a)
        a = gmul(a, a)
        e >>= 1
    return r


def ginv(a):
    # a^(2^64-2)
    return gpow(a, (1 << 64) - 2)


def frob(a, k):
    """a^(2^k)"""
    for _ in range(k % 64):
        a = gmul(a, a)
    return a


def bit(v, i):
    return (v >> i) & 1


def f2_span(vecs):
    """basis of F2-span of list of 64-bit ints (row-echelon)."""
    basis = []
    for v in vecs:
        for b in basis:
            hb = b.bit_length() - 1
            if (v >> hb) & 1:
                v ^= b
        if v:
            basis.append(v)
            basis.sort(key=lambda x: -x.bit_length())
    return basis


if __name__ == '__main__':
    # sanity: irreducibility -> every nonzero element invertible
    import random
    for _ in range(200):
        a = random.getrandbits(64) | 1
        assert gmul(a, ginv(a)) == 1
    assert gmul(0, 5) == 0
    # frobenius consistency
    a = 0x123456789abcdef
    assert frob(a, 1) == gmul(a, a)
    assert frob(a, 2) == gpow(a, 4)
    print('GF(2^64) ok, modulus 0x%X' % MOD)
