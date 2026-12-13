import hashlib
import hmac
import itertools

M32 = 0xFFFFFFFF
INIT = [0x92598781, 0x82aeb4a7, 0x14c99395, 0x37c6c1e2,
        0xbc7b3693, 0x902f0297, 0xbeb479bd, 0xe784e035]
K = 0x85ebca6b
SIG = bytes.fromhex('bc7394c1aa050c10ab8c32c267269224'
                    '0d2aa8e39650e0d23a11ea2961049083')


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


def run(counts, blocksc, final, bufbytes):
    s = list(INIT)
    off = 0
    for cnt in counts:
        for k in range(cnt):
            w = int.from_bytes(bufbytes[off:off + 4], 'little') if off + 4 <= len(bufbytes) else 0
            idx = off // 4
            s[idx & 7] ^= w
            s[idx & 7] &= M32
            off += 4
            if (idx + 1) % 8 == 0:
                for _ in range(blocksc):
                    one_round(s)
    for _ in range(final):
        one_round(s)
    return b''.join(v.to_bytes(4, 'little') for v in s)


Z = bytes(160)
cands = {
    'A[4,8,8,8,8]': [4, 8, 8, 8, 8],
    'B[8,4,4,4,4]': [8, 4, 4, 4, 4],
    'C[4,8,8,4,8]': [4, 8, 8, 4, 8],
    'D[8,8,8,4,8]': [8, 8, 8, 4, 8],
    'E[8,4,8,4,8]': [8, 4, 8, 4, 8],
}
for name, c in cands.items():
    for blocksc in (1, 2):
        for final in (10, 20, 8):
            g = run(c, blocksc, final, Z)
            mac = hmac.new(g, b'D6CODE', hashlib.sha256).digest()
            if mac == SIG:
                print('HIT', name, blocksc, final, g.hex())
            else:
                print('no ', name, blocksc, final, g.hex()[:16])
