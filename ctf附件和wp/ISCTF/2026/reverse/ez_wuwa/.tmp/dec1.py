import sys
sys.stdout.reconfigure(encoding='utf-8')
consts = [
    (0x00, 0x88E6AEBDE8AC9CE6),
    (0x08, 0xE784AFE89796E698),
    (0x10, 0x9AAEE58EB8E4A7BA),
    (0x18, 0xBDE5B0AEE8A3B8E9),
]
# build the 45 bytes in memory order as written by the movabs sequence
import struct
buf = bytearray(64)
struct.pack_into('<Q', buf, 0x00, 0x88E6AEBDE8AC9CE6)
struct.pack_into('<Q', buf, 0x08, 0xE784AFE89796E698)
struct.pack_into('<Q', buf, 0x10, 0x9AAEE58EB8E4A7BA)
struct.pack_into('<Q', buf, 0x18, 0xBDE5B0AEE8A3B8E9)
struct.pack_into('<Q', buf, 0x1d, 0xE5B2B7E595BDE5B0)
struct.pack_into('<Q', buf, 0x25, 0x8280E398ADE581B0)
s = bytes(buf[:0x2d])
print(s.hex())
print(s.decode('utf-8', 'replace'))
print('len', len(s))
