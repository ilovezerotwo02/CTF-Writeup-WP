M32 = 0xFFFFFFFF

INIT = [0x92598781, 0x82aeb4a7, 0x14c99395, 0x37c6c1e2,
        0xbc7b3693, 0x902f0297, 0xbeb479bd, 0xe784e035]

K = 0x85ebca6b


def ror(x, n):
    x &= M32
    return ((x >> n) | (x << (32 - n))) & M32


def qr(s, a, b, c, d):
    s[a] = (s[a] + s[b]) & M32
    s[d] = ror(s[d] ^ s[a], 16)
    s[c] = (s[c] + s[d]) & M32
    s[b] = ror(s[b] ^ s[c], 20)
    s[a] = (s[a] + s[b]) & M32
    s[d] = ror(s[d] ^ s[a], 24)
    s[c] = (s[c] + s[d]) & M32
    s[b] = ror(s[b] ^ s[c], 25)


def one_round(s):
    qr(s, 0, 1, 2, 3)
    qr(s, 4, 5, 6, 7)
    qr(s, 0, 5, 2, 7)
    qr(s, 4, 1, 6, 3)
    for i in range(8):
        v = s[i]
        s[i] = ((v * K) & M32) ^ (v >> 13)


def scramble(s, n):
    for _ in range(n):
        one_round(s)


def gate(p0, p1, p2, p3, p4):
    """p0=hex2(16) p1=hex3(32) p2=hex6(32) p3=hex4(16) p4=hex8(32)"""
    s = list(INIT)
    bufs = [p0, p1, p2, p3, p4]
    counts = [4, 8, 8, 4, 8]
    w26 = 0
    for buf, cnt in zip(bufs, counts):
        assert len(buf) == cnt * 4, (len(buf), cnt * 4)
        for k in range(cnt):
            w = int.from_bytes(buf[k * 4:k * 4 + 4], 'little')
            idx = w26 & 7
            s[idx] ^= w
            s[idx] &= M32
            w26 += 1
            if (w26 & 7) == 0:
                scramble(s, 2)
    scramble(s, 10)
    return b''.join(v.to_bytes(4, 'little') for v in s)


if __name__ == '__main__':
    import hashlib
    import hmac
    sig = bytes.fromhex('bc7394c1aa050c10ab8c32c267269224'
                        '0d2aa8e39650e0d23a11ea2961049083')
    g = gate(bytes(16), bytes(32), bytes(32), bytes(16), bytes(32))
    print('gate(zeros) =', g.hex())
    mac = hmac.new(g, b'D6CODE', hashlib.sha256).digest()
    print('hmac        =', mac.hex())
    print('classes.sig =', sig.hex())
    print('MATCH' if mac == sig else 'MISMATCH')
