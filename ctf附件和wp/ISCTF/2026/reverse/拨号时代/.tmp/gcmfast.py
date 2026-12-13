"""Fast GCM tag checker + curated/parameterized search for the D6O1 inner layer."""
import hashlib
import itertools
import struct
import zipfile

import t20
import t23
import rsa as rsamod
from aesgcm import AES
from gatetest import gate

M32 = (1 << 128) - 1
R = 0xe1000000000000000000000000000000


def gmul(x, y):
    z = 0
    v = y
    for i in range(128):
        if (x >> (127 - i)) & 1:
            z ^= v
        if v & 1:
            v = (v >> 1) ^ R
        else:
            v >>= 1
    return z


def ghash_pow(h, n):
    """H^n in GF(2^128)."""
    res = 1 << 127  # identity for this convention? use simple repeated mul
    return res


def blocks(data):
    out = []
    for i in range(0, len(data), 16):
        b = data[i:i + 16]
        if len(b) < 16:
            b = b + bytes(16 - len(b))
        out.append(int.from_bytes(b, 'big'))
    return out


def ghash_with_pow(h, blks, hpow_cache):
    """GHASH of concatenated blocks, returns raw poly value (no shift)."""
    y = 0
    for b in blks:
        y = gmul(y ^ b, h)
    return y


class GCMSearcher:
    def __init__(self, ct, tag, nonce):
        self.ct = ct
        self.tag = int.from_bytes(tag, 'big')
        self.nonce = nonce
        self.ctblks = blocks(ct)
        self.lc = len(ct) * 8

    def build_ct_part(self, h, aadblks):
        """Return function: ghash(aad) contribution of (aad || ct || lens)."""
        # GHASH(A||C||len) = GHASH(A)*H^(m+1) + GHASH(C||len)
        # compute GHASH(C || len_block)
        y = 0
        for b in self.ctblks:
            y = gmul(y ^ b, h)
        lenblk = ((len(aadblks) * 16 * 8) << 64) | self.lc
        y = gmul(y ^ lenblk, h)
        # now gh(aad) = gmul(ghashA, h^(len(ctblks)+1))
        return y

    def tag_for(self, key, aad):
        h = int.from_bytes(AES(key).encrypt(bytes(16)), 'big')
        ab = blocks(aad)
        y = self.build_ct_part(h, ab)
        # add aad contribution
        ya = 0
        for b in ab:
            ya = gmul(ya ^ b, h)
        hp = h
        for _ in range(len(self.ctblks) + 1):
            hp = gmul(hp, h) if False else hp
        # need H^(m+1) where m = len(ctblks)+1 blocks after aad
        n = len(self.ctblks) + 1
        hpow = 1 if False else None
        # compute H^n by repeated multiply
        acc = h
        # identity is 1<<127 under this mul? use direct: H^1 = h
        res = None
        for i in range(n):
            if i == 0:
                res = h
            else:
                res = gmul(res, h)
        g = gmul(ya, res) ^ y
        j0 = self.nonce + b'\x00\x00\x00\x01'
        ek = AES(key).encrypt(j0)
        tag = g ^ int.from_bytes(ek, 'big')
        return tag
