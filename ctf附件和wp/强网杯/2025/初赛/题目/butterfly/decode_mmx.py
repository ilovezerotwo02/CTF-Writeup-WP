#!/usr/bin/env python3
# butterfly：纯 Python 逆 MMX 编码
# 关键：原程序只编码完整 8 字节块（循环上界 (size-1)>>3），尾部原样保留
import struct, sys

KEY8 = b"MMXEncode"          # "MMXEncode2024"[:8]

def decrypt_block(block, key=KEY8):
    d = struct.unpack('<Q', block)[0]
    k = struct.unpack('<Q', key)[0]
    res = 0
    for i in range(8):                                # 逆 _m_paddb（逐字节减）
        b = (d >> 8 * i) & 0xFF
        kb = (k >> 8 * i) & 0xFF
        res |= ((b - kb) & 0xFF) << 8 * i
    res = (res >> 1) | ((res & 1) << 63)              # 逆 rol64(,1)
    swp = 0
    for i in (0, 16, 32, 48):                         # 逆 16 位字内字节交换
        w = (res >> i) & 0xFFFF
        swp |= (((w & 0xFF) << 8) | (w >> 8)) << i
    return struct.pack('<Q', swp ^ k)                 # 逆 xor

def decode(data):
    out = bytearray()
    full = (len(data) - 1) >> 3                       # 只编码这么多块
    for i in range(full):
        out += decrypt_block(data[i * 8:i * 8 + 8])
    out += data[full * 8:]                            # 尾部原样拼回
    return bytes(out)

def main(path):
    data = open(path, 'rb').read()
    print(repr(decode(data)))

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else "encode.dat")
    # $ python decode_mmx.py encode.dat
    # b'flag{butter_fly_mmx_encode_7778167}\n'
