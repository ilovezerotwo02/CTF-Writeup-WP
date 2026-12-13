#!/usr/bin/env python3
# somebox: mix / inverse_mix（xor-shift + rol64 7 + 高低 32 位互换）
MASK = (1 << 64) - 1


def rol64(x, n):
    return ((x << n) | (x >> (64 - n))) & MASK


def ror64(x, n):
    return rol64(x, 64 - n)


def mix(x):
    x &= MASK
    x ^= (x >> 33)
    x &= MASK
    x = rol64(x, 7)
    x ^= (x << 27) & MASK
    x &= MASK
    # 高低 32 位互换
    hi, lo = (x >> 32) & 0xffffffff, x & 0xffffffff
    return ((lo << 32) | hi) & MASK


def inverse_mix(y):
    y &= MASK
    hi, lo = (y >> 32) & 0xffffffff, y & 0xffffffff
    x = ((lo << 32) | hi) & MASK
    # 逆 x ^= x << 27
    t = x
    for _ in range(2):
        t ^= (x << 27) & MASK
    # 逐位移位版本的逆更严谨：
    x = y
    hi, lo = (x >> 32) & 0xffffffff, x & 0xffffffff
    x = ((lo << 32) | hi) & MASK
    x = ror64(x, 7)
    # 逆 x ^= x >> 33
    v = x
    for sh in (33, 33):
        v = x ^ (v >> sh)
    return v & MASK


if __name__ == '__main__':
    for v in (0, 1, 0xdeadbeefcafebabe, 0xffffffffffffffff):
        assert inverse_mix(mix(v)) == v, hex(v)
    print("mix/inverse_mix OK")
