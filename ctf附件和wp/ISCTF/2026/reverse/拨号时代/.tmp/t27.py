import struct

SO = 'apk/lib/arm64-v8a/libdial.so'
so = open(SO, 'rb').read()
M32 = 0xffffffff

src = so[0x6a21:0x6a21 + 0x4ec]
print('src len', len(src))

w11 = 0x74d84f23
w10 = 0x1b873593
out = bytearray()
for i in range(0x4ec):
    w11 ^= (w11 << 13) & M32
    w11 &= M32
    w10 ^= w10 >> 7
    w11 ^= w11 >> 17
    w10 ^= (w10 << 9) & M32
    w10 &= M32
    w11 ^= (w11 << 5) & M32
    w11 &= M32
    w10 ^= w10 >> 13
    w13 = (w11 ^ (w10 >> 4)) & M32
    out.append(src[i] ^ (w13 & 0xff))

# checksum
w8 = 0x9e3779b9
w10c = 0x85ebca6b
for i, b in enumerate(out):
    w11 = (b + (w8 >> 3)) & M32
    w11 = (i + w11) & M32
    w8 = (w11 ^ ((w8 << 5) & M32)) & M32
    w10c = (w8 * w10c) & M32
    w10c = (w10c + ((b << 3) & M32)) & M32
chk = (w10c ^ w8) & M32
print('checksum %08x expect b440a4c0 -> %s' % (chk, chk == 0xb440a4c0))
open('shellcode.bin', 'wb').write(bytes(out))
print('head', bytes(out[:32]).hex())
