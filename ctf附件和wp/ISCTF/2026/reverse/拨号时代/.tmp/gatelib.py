"""Bridge.gate 复刻 —— 来自 libdial.so @0x14e84 + 解密后的 shellcode (0x100078/0x1001ec)。

shellcode 明文取法：libdial.so 里 .rodata 附近的 1260 字节常量表（文件偏移 0x6a21），
用两个 xorshift32 序列 XOR 解密，再用 0x9e3779b9/0x85ebca6b 的哈希校验 == 0xb440a4c0。

gate(hex2, hex3, hex6, hex4, hex8) -> 32 字节
"""
import struct

M32 = 0xFFFFFFFF


def rol(x, n):
    x &= M32
    n &= 31
    return ((x << n) | (x >> (32 - n))) & M32


def ror(x, n):
    x &= M32
    n &= 31
    return ((x >> n) | (x << (32 - n))) & M32


# ---- 常量表解密 ----
RODATA_OFF = 0x6A21
BLOB_LEN = 0x4EC


def decrypt_gate_blob(so_bytes):
    blob = so_bytes[RODATA_OFF:RODATA_OFF + BLOB_LEN]
    assert len(blob) == BLOB_LEN, len(blob)
    w11 = 0x74D84F23
    w10 = 0x1B873593
    out = bytearray(BLOB_LEN)
    for i in range(BLOB_LEN):
        w11 = (w11 ^ ((w11 << 13) & M32)) & M32
        w10 ^= w10 >> 7
        w11 ^= w11 >> 17
        w10 = (w10 ^ ((w10 << 9) & M32)) & M32
        w11 = (w11 ^ ((w11 << 5) & M32)) & M32
        w10 ^= w10 >> 13
        w13 = (w11 ^ (w10 >> 4)) & M32
        out[i] = blob[i] ^ (w13 & 0xFF)
    return bytes(out)


def verify_gate_blob(blob):
    """0x15180..0x151b8 的哈希校验，应为 0xb440a4c0。"""
    w8 = 0x9E3779B9
    w10 = 0x85EBCA6B
    for i, b in enumerate(blob):
        w11 = b
        w12 = b
        w11 = (w11 + (w8 >> 3)) & M32
        w11 = (w11 + i) & M32
        w8 = (w11 ^ ((w8 << 5) & M32)) & M32
        w10 = (w8 * w10) & M32
        w10 = (w10 + ((w12 << 3) & M32)) & M32
    w8 = (w10 ^ w8) & M32
    return w8 == 0xB440A4C0


# ---- shellcode 的 mix 函数 (0x1001ec) ----
INIT_STATE = [0x92598781, 0x82AEB4A7, 0x14C99395, 0x37C6C1E2,
              0xBC7B3693, 0x902F0297, 0xBEB479BD, 0xE784E035]

MUL = 0x85EBCA6B


def mix_rounds(s, rounds):
    s = list(s)
    for _ in range(rounds):
        # 前半 quarter-round (0,1,2,3)，旋转 16/20/24/25
        s[0] = (s[0] + s[1]) & M32
        s[3] = ror(s[3] ^ s[0], 16)
        s[2] = (s[2] + s[3]) & M32
        s[1] = ror(s[1] ^ s[2], 20)
        s[0] = (s[0] + s[1]) & M32
        s[3] = ror(s[3] ^ s[0], 24)
        s[2] = (s[2] + s[3]) & M32
        s[1] = ror(s[1] ^ s[2], 25)
        # 后半 quarter-round (4,5,6,7)
        s[4] = (s[4] + s[5]) & M32
        s[7] = ror(s[7] ^ s[4], 16)
        s[6] = (s[6] + s[7]) & M32
        s[5] = ror(s[5] ^ s[6], 20)
        s[4] = (s[4] + s[5]) & M32
        s[7] = ror(s[7] ^ s[4], 24)
        s[6] = (s[6] + s[7]) & M32
        s[5] = ror(s[5] ^ s[6], 25)
        # 对角 quarter-round (0,5,2,7)
        s[0] = (s[0] + s[5]) & M32
        s[7] = ror(s[7] ^ s[0], 16)
        s[2] = (s[2] + s[7]) & M32
        s[5] = ror(s[5] ^ s[2], 20)
        s[0] = (s[0] + s[5]) & M32
        s[7] = ror(s[7] ^ s[0], 24)
        s[2] = (s[2] + s[7]) & M32
        s[5] = ror(s[5] ^ s[2], 25)
        # 对角 quarter-round (4,1,6,3)
        s[4] = (s[4] + s[1]) & M32
        s[3] = ror(s[3] ^ s[4], 16)
        s[6] = (s[6] + s[3]) & M32
        s[1] = ror(s[1] ^ s[6], 20)
        s[4] = (s[4] + s[1]) & M32
        s[3] = ror(s[3] ^ s[4], 24)
        s[6] = (s[6] + s[3]) & M32
        s[1] = ror(s[1] ^ s[6], 25)
        # 扩散
        for i in range(8):
            v = s[i]
            s[i] = ((v * MUL) & M32) ^ (v >> 13)
    return s


# 每个参数的"字数"：x20==0 -> 4, x20==3 -> 4, 其它 -> 8
WORD_COUNTS = [4, 8, 8, 4, 8]


def gate(hex2, hex3, hex6, hex4, hex8):
    args = [hex2, hex3, hex6, hex4, hex8]
    for a, n in zip(args, WORD_COUNTS):
        assert len(a) == n * 4, (len(a), n)
    state = list(INIT_STATE)
    counter = 0
    for a in args:
        words = list(struct.unpack('<%dI' % (len(a) // 4), a))
        # 每次吸收 8 个字（不足 8 个的话也按 8 个字边界处理——实际每个参数都是 4 或 8 的倍数）
        for w in words:
            state[counter & 7] ^= w
            counter += 1
            if counter & 7 == 0:
                state = mix_rounds(state, 2)
    state = mix_rounds(state, 10)
    return struct.pack('<8I', *state)


if __name__ == '__main__':
    import hashlib
    import hmac
    import os
    import sys

    here = os.path.dirname(os.path.abspath(__file__))
    so = open(os.path.join(here, 'apk', 'lib', 'arm64-v8a', 'libdial.so'), 'rb').read()
    blob = decrypt_gate_blob(so)
    print('gate blob checksum ok?', verify_gate_blob(blob))

    # 用 classes.dex + classes.sig 做 oracle
    dex = open(os.path.join(here, 'apk', 'classes.dex'), 'rb').read()
    sig = open(os.path.join(here, 'apk', 'assets', 'classes.sig'), 'rb').read()
    key = gate(bytes(16), bytes(32), bytes(32), bytes(16), bytes(32))
    mac = hmac.new(key, b'D6CODE', hashlib.sha256)
    mac.update(hashlib.sha256(dex).digest())
    got = mac.digest()
    print('gate(all-zero) =', key.hex())
    print('hmac =', got.hex())
    print('sig  =', sig.hex())
    print('MATCH' if got == sig else 'MISMATCH')
    sys.exit(0 if got == sig else 1)
