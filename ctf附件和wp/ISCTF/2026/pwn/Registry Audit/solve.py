#!/usr/bin/env python3
"""Registry Audit — 离线还原 sealed.rec 的三个分支输出"""
M = 0xffffffff

def rot(x, n):
    x &= M
    return ((x << n) | (x >> (32 - n))) & M

tab_a = bytes.fromhex('511f9c3d02e74a86bd31705c28af46e9930c67d23b84f01ac5782e069b4de357')
tab_b = bytes.fromhex('2c910ed748b3156af2398503be57c8217de61b9440af0ad368358c12f95eb127')
tab_c = bytes.fromhex('aa139cc37e7a6b719ad1e324780b61347f5e')
tab_d = bytes.fromhex('0000000000001a436e010d5f1f03316f19580a0006595437046b005106372b084e4b1600')
tab_e = bytes.fromhex('0000000000001e516b1737415c186b445d11')

a, b = 0x1234abcd, 0x89abcdef
for i in range(0x20):
    a = (rot(a, 5) + tab_a[i]) & M
    b ^= (a * 0x85ebca6b) & M
    b = rot(b, 7)

st = [a, b, a ^ b, (a + b) & M, rot(a, 13), rot(b, 17),
      a ^ 0x5a5a5a5a, b ^ 0xa5a5a5a5]
print('g_state  :', ' '.join(f'{x:08x}' for x in st))

def mix(w):
    t = (w[0] ^ (w[0] << 11)) & M
    w[0], w[1], w[2] = w[1], w[2], w[3]
    w[3] = (w[3] ^ (w[3] >> 0x13) ^ t ^ (t >> 8)) & M
    return w[3]

w = [(st[0] ^ 0x13579bdf) & M, (st[1] ^ 0x2468ace0) & M,
     (st[2] ^ 0x0f1e2d3d) & M, (st[3] ^ 0x7e5a4c3b) & M]
ks = [((mix(w) >> 24) & 0xff) for _ in range(0x24)]
print('keystream:', bytes(ks).hex())

sealed = bytes.fromhex('780631e6c579e09e90081f156381e841c01c')
buf = bytearray(0x24)
buf[:0x12] = sealed
for i in range(0x12, 0x24):
    buf[i] = tab_c[i - 0x12] ^ (st[(i - 0x12) & 7] & 0xff)

mid = bytes(buf[i] ^ ks[i] ^ tab_b[(i * 5 + 7) & 0x1f] for i in range(0x24))

print()
print('branch1 (g_book+0x3c==0x40)      :', bytes(mid[i] ^ tab_d[i] for i in range(0x24)).decode())
print('branch2 (len!=0x40, g_book+0x40!=0):', bytes(mid[i] ^ tab_e[i] for i in range(0x12)).decode())
print('branch3 (len!=0x40, g_book+0x40==0):', mid.decode())
print()
print('=> FLAG:', mid.decode())
