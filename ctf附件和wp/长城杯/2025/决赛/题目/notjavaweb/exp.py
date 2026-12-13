#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
notjavaweb / payload.enc 解密脚本
第三届「长城杯」网数智安全大赛（防护赛）总决赛，2026-04-28 福州

来源：lrhtony《2026 长城杯 决赛 部分Writeup》
      https://lrhtony.cn/2026/07/03/CCB-2026-Final
      先知 Eviden《第三届"长城杯"...总决赛Java题部分》
      https://xz.aliyun.com/news/92085

两步：
  1) decrypt_payload()  —— 按 JAR 里 VM 程序的语义解 payload.enc，得到 Rust ELF 后门
  2) decrypt_traffic()  —— 用后门里的魔改 AES 解密其外发密文，得到 flag
"""

# ---------------------------------------------------------------- 第 1 步

def decrypt_payload(input_file="payload.enc", output_file="decrypt"):
    """还原 VM 程序的等价实现。

    VM 的循环体语义（[7]..[57]）：
        byte = data[i]
        t    = (byte ^ key) & 0xFF
        t    = (t - i) & 0xFF
        data[i] = t
        key  = t ^ 55
    初值 key = 102，i 从 0 开始，到 len(data)-1。
    """
    with open(input_file, 'rb') as f:
        raw = f.read()

    key = 102
    out = bytearray()
    for i, b in enumerate(raw):
        t = (b ^ key) & 0xFF
        t = (t - i) & 0xFF
        out.append(t)
        key = t ^ 55

    with open(output_file, 'wb') as f:
        f.write(out)

    assert out[:4] == b'\x7fELF', "解出来不是 ELF，检查 payload.enc 与 key 初值"
    print(f"[+] {output_file}: {len(out)} bytes, ELF ok")
    return bytes(out)


# ---------------------------------------------------------------- 第 2 步
# 后门里的魔改 AES：S 盒整体替换、ShiftRows 用 [0,3,1,2]、RCON 在 0x6A70、
# 每块先做行列转置。以下 SBOX / IV / KEY / 密文 均从二进制与抓包中抠出。

SBOX = [
    0xC5,0xEA,0xB8,0x6C,0x91,0xA2,0x11,0x44,0x05,0xBA,0x76,0x99,0x45,0x53,0xEF,0x54,
    0xA5,0xF9,0x90,0x06,0xF6,0x28,0xEB,0x48,0x85,0x66,0x64,0x5C,0x3A,0x0E,0xE7,0x1B,
    0xF5,0x70,0xDB,0xA1,0x6F,0xE4,0xCE,0xCF,0xB6,0xE2,0xD9,0xA4,0xD2,0xB2,0xE9,0xC7,
    0xE5,0x9D,0xFE,0x2E,0xFF,0x84,0x09,0x50,0xD0,0x41,0x20,0x5F,0xD4,0x4D,0xAA,0x61,
    0xDD,0x15,0x1F,0x26,0xCA,0xFD,0x1D,0xBD,0x7A,0x57,0xBF,0x46,0x40,0xB3,0x2A,0x93,
    0x96,0x39,0x56,0xBE,0xCB,0x9C,0x9F,0xF1,0x4E,0x49,0x7E,0x8E,0xD3,0xB9,0xC4,0xFA,
    0xD5,0x67,0x03,0x1A,0x58,0x55,0x30,0x7F,0x32,0xC3,0x8F,0xDF,0xA3,0xD1,0x0F,0xDA,
    0x4F,0x88,0x6D,0xC1,0x37,0xD6,0x62,0x17,0xA7,0x19,0x6B,0x27,0x98,0xA9,0x7D,0x0C,
    0x23,0x82,0xAD,0x52,0x42,0x68,0xDE,0x1E,0xA8,0x3B,0x33,0x3D,0x43,0x9B,0x13,0x0B,
    0xF0,0xCC,0x8C,0x01,0x12,0x75,0xEE,0x47,0x07,0x8B,0x14,0x2B,0xD8,0xAE,0x04,0x87,
    0x86,0xDC,0xBB,0xE8,0xE6,0x3C,0x78,0x77,0xC2,0xE0,0x69,0x29,0x02,0xB1,0x35,0xB5,
    0x00,0x7C,0x83,0xC8,0x18,0x8A,0x60,0x36,0x24,0xC9,0xFB,0x38,0xAF,0x80,0xB0,0x31,
    0xCD,0x59,0x94,0xC6,0x4C,0xD7,0xC0,0x71,0xE1,0xED,0x8D,0x79,0x3F,0x4B,0x72,0x9E,
    0x3E,0x08,0x2C,0x9A,0x0A,0x63,0x22,0x5B,0x1C,0x5A,0x25,0xF8,0x4A,0xF7,0xA0,0xE3,
    0x6A,0x2F,0x89,0x74,0x7B,0x5E,0x2D,0x5D,0xBC,0x95,0xA6,0x0D,0x16,0xFC,0xAC,0x34,
    0xF4,0x51,0xAB,0x6E,0x92,0xEC,0xB4,0x97,0x81,0x65,0xF3,0xB7,0x73,0x10,0x21,0xF2,
]

CUSTOM_RCON = [0x00,0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1B,0x36]

IV  = bytes([0x8E,0x1A,0xF6,0x55,0x30,0xC9,0x74,0xBB,0x2D,0x97,0x4E,0x11,0x60,0xDA,0xA7,0x3C])
KEY = bytes([0x4A,0x7F,0x2C,0x91,0xB3,0x5E,0xD8,0x16,0xFA,0x43,0x09,0xCC,0x7B,0xE5,0x28,0x3D])

CIPHERTEXT_HEX = (
    "08a76a304f8a7d64baace233c30d8e78"
    "9e27ec1ae589e7b36252ea00ecf2a9c2"
    "74b18754f4758095956a08dc1c6793e0"
    "7cf91658ae232ac3935aa17c03294a62"
    "5c90ba2ef4b482ffb145388829ed5554"
)


def get_inverse_sbox(sbox):
    inv = [0] * 256
    for i, v in enumerate(sbox):
        inv[v] = i
    return inv


INV_SBOX = get_inverse_sbox(SBOX)


def gmul(a, b):
    """GF(2^8) 乘法"""
    p = 0
    for _ in range(8):
        if b & 1:
            p ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return p


def inv_sub_bytes(state):
    return [INV_SBOX[b] for b in state]


def inv_shift_rows(state):
    """二进制用行主序表 [0,3,1,2]，逆变换按同一张表回填"""
    out = [0] * 16
    shifts = [0, 3, 1, 2]
    for row, shift in enumerate(shifts):
        base = row * 4
        for col in range(4):
            out[base + ((shift + col) & 3)] = state[base + col]
    return out


def inv_mix_columns(state):
    out = list(state)
    for c in range(4):
        s0, s1, s2, s3 = state[c], state[4 + c], state[8 + c], state[12 + c]
        out[c]      = gmul(s0, 14) ^ gmul(s1, 11) ^ gmul(s2, 13) ^ gmul(s3, 9)
        out[4 + c]  = gmul(s0, 9)  ^ gmul(s1, 14) ^ gmul(s2, 11) ^ gmul(s3, 13)
        out[8 + c]  = gmul(s0, 13) ^ gmul(s1, 9)  ^ gmul(s2, 14) ^ gmul(s3, 11)
        out[12 + c] = gmul(s0, 11) ^ gmul(s1, 13) ^ gmul(s2, 9)  ^ gmul(s3, 14)
    return out


def key_expansion(key, nk=4, nr=10, rcon=CUSTOM_RCON):
    total = 4 * (nr + 1)
    w = [0] * (total * 4)
    for i in range(nk * 4):
        w[i] = key[i]

    for i in range(nk, total):
        temp = [w[4 * (i - 1)], w[4 * (i - 1) + 1], w[4 * (i - 1) + 2], w[4 * (i - 1) + 3]]
        if i % nk == 0:
            temp = [temp[1], temp[2], temp[3], temp[0]]       # RotWord
            temp = [SBOX[b] for b in temp]                    # SubWord
            temp[0] ^= rcon[i // nk]
        for j in range(4):
            w[4 * i + j] = w[4 * (i - nk) + j] ^ temp[j]

    return [w[r * 16: r * 16 + 16] for r in range(nr + 1)]


def add_round_key(state, rk):
    out = list(state)
    for col in range(4):
        for row in range(4):
            out[4 * row + col] ^= rk[4 * col + row]
    return out


def block_to_state(block):
    state = [0] * 16
    for col in range(4):
        for row in range(4):
            state[4 * row + col] = block[4 * col + row]
    return state


def state_to_block(state):
    block = [0] * 16
    for col in range(4):
        for row in range(4):
            block[4 * col + row] = state[4 * row + col]
    return bytes(block)


def aes_decrypt_block(ct, round_keys, nr=10):
    state = block_to_state(ct)
    state = add_round_key(state, round_keys[nr])
    for r in range(nr - 1, 0, -1):
        state = inv_shift_rows(state)
        state = inv_sub_bytes(state)
        state = add_round_key(state, round_keys[r])
        state = inv_mix_columns(state)
    state = inv_shift_rows(state)
    state = inv_sub_bytes(state)
    state = add_round_key(state, round_keys[0])
    return state_to_block(state)


def cbc_decrypt(ct, key, iv, rcon=CUSTOM_RCON):
    rk = key_expansion(key, rcon=rcon)
    pt = bytearray()
    prev = iv
    for i in range(0, len(ct), 16):
        blk = ct[i:i + 16]
        dec = aes_decrypt_block(blk, rk)
        pt.extend(bytes(d ^ p for d, p in zip(dec, prev)))
        prev = blk
    return bytes(pt)


def decrypt_traffic(hexstr=CIPHERTEXT_HEX, key=KEY, iv=IV):
    ct = bytes.fromhex(hexstr)
    out = cbc_decrypt(ct, key, iv)
    pad = out[-1]
    if 0 < pad <= 16 and out.endswith(bytes([pad]) * pad):
        out = out[:-pad]
    print(out.decode(errors="replace"))
    return out


if __name__ == "__main__":
    import os
    if os.path.exists("payload.enc"):
        decrypt_payload()
    decrypt_traffic()
