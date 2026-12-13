"""精确复刻 0x1011110..0x1011174 的 eor 折叠，验证 ctx[+2] 是否满足校验。"""
import struct
import sys

M32 = 0xFFFFFFFF


def sbfx(v, lsb, width):
    x = (v >> lsb) & ((1 << width) - 1)
    if x & (1 << (width - 1)):
        x -= (1 << width)
    return x & M32


def fold(data, w26=0x8320EDB8, w1=0x76DC4190, v3=None, v4=None):
    if v3 is None:
        v3 = [0] * 4
    if v4 is None:
        v4 = [0] * 4
    w14 = M32
    for byte in data:
        w15 = byte & 0xFF
        w14 = (w14 ^ w15) & M32
        v5 = [w14] * 4
        t15 = sbfx(w14, 0, 1)
        t16 = (w14 << 30) & M32
        t15 = t15 & w26
        v5 = [v5[k] & v3[k] for k in range(4)]
        w14 = (t15 ^ ((w14 & M32) >> 1)) & M32
        # (t16 asr 31) = 0 or 0xFFFFFFFF
        asr = M32 if (t16 & 0x80000000) else 0
        t15b = w26 & asr
        w15b = (t15b ^ ((w14 & M32) >> 1)) & M32
        w14_26 = (w14 << 26) & M32
        v5 = [M32 if v5[k] == 0 else 0 for k in range(4)]   # cmeq #0
        t16a = (w15b << 26) & M32
        asr2 = M32 if (w14_26 & 0x80000000) else 0
        w14a = w1 & asr2
        v5 = [v4[k] & (~v5[k] & M32) for k in range(4)]     # bic
        asr3 = M32 if (t16a & 0x80000000) else 0
        t16b = w26 & asr3
        w15c = (t16b ^ ((w15b & M32) >> 6)) & M32
        # ext v6 = v5[8:24]  (byte rotate by 8)
        vb = b''.join(struct.pack('<I', v5[k]) for k in range(4))
        v6 = vb[8:24]
        v5b = bytes(a ^ b for a, b in zip(vb, v6))          # 8b xor
        d5 = int.from_bytes(v5b[:8], 'little')
        x17 = d5
        x16 = (x17 >> 32) & M32
        w17 = x17 & M32
        w14 = (w17 ^ w14a) & M32
        w14 = (w14 ^ w15c) & M32
        w14 = (w14 ^ x16) & M32
    return w14 & M32


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    text = bytes.fromhex('435458353a43373a3131340a6c696e653a206469616c2d706f6f6c2d410a6368')
    fw = open(r'.tmp\apk\assets\dsp_handler.bin', 'rb').read()
    v3 = list(struct.unpack('<4I', fw[0x290:0x2A0]))
    v4 = list(struct.unpack('<4I', fw[0x1E0:0x1F0]))
    print('v3(0x290) =', [hex(x) for x in v3])
    print('v4(0x1e0) =', [hex(x) for x in v4])
    for n in (47, 48):
        F = fold(text[:n], v3=v3, v4=v4)
        print('fold(%d bytes) = %#010x  need ctx[+2] = %#010x' % (n, F, F ^ M32))
    print('text =', text)


if __name__ == '__main__':
    main()
