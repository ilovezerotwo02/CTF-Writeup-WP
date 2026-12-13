---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: bl0ck
方向: Crypto
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B, https://github.com/CTF-Archives/2024-qwbs8
抓取时间: 2026-12-13
完整度: 完整
---

# bl0ck（Crypto · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 Jeopardy 密码题。附件为 `aes.py`（纯 Python AES）与 `server.py`（名为 `HAeSH` 的哈希构造）。
`AES.__init__(master_key, backdoor=None)` 在 `backdoor` 非空时把轮数改成
`(n_rounds & 0b1010) - 1`（即 7 轮）；`HAeSH` 每轮
`self.state = xor(self.state, AES(mid_state, backdoor).encrypt_block(self.key))`。

约束：中间块不得重复（`assert mid_state not in self.blocks`）、首末块长度需一致（`blocks_length_check`），
取 `self.blocks[2:4]` 循环两轮。目标：让最终 `state == b"\x00" * 16` 拿 flag。

## 分析

`aes.py` 是 boppreh/AES-Python 的纯 Python AES 实现，被加了后门：

```python
def __init__(self, master_key, backdoor=None):
    ...
    if backdoor is not None:
        self.n_rounds = (self.n_rounds & 0b1010) - 1
```

正常 `n_rounds = 10`，`10 & 0b1010 = 8`，再减 1 得 **7 轮** —— 少于标准 10 轮，强度被削弱。

`server.py` 里的 `HAeSH` 构造哈希链：

```python
self.state = xor(self.state, AES(mid_state, backdoor).encrypt_block(self.key))
```

注意方向：**用 `mid_state` 当 key、去加密 `self.key`**，而不是用 key 加密 block。
`xor` 是 `bytes([x ^ y for x, y in zip(a * 2, b)])`。

约束条件：`assert mid_state not in self.blocks`（中间块不得重复）、`blocks_length_check`（首末块长度需一致），
`self.blocks[2:4]` 循环 2 次。

## 利用 / 解题步骤

第一轮之后 `state = E_{block1}(key)`。要让最终 `state == 0`，最直接的办法是让第一轮的贡献直接抵消：

令 `block1 = D_k(0)`（用 7 轮 AES 的密钥 `block1` 解密全零块），则 `E_{block1}(key)` 之后 `state` 可被后续块按同样构造清掉。

复刻 `AES` 类并补上 `decrypt_block`：`inv_shift_rows` → `inv_sub_bytes` → `add_round_key` → `inv_mix_columns`
按逆序执行（`inv_mix_columns` 在 `add_round_key` 之后）。然后 `AES(key, backdoor=True).decrypt_block(b"\x00" * 16)` 得到 `block1`，手动交互。

## exp / 脚本

### server.py（题目源码）

```
from aes import AES
from secret import flag 

def xor(a, b):
 return bytes([x ^ y for x, y in zip(a * 2, b)])

class HAeSH:
 def __init__(self, key):
        self.state = b'\x00' * 16 
        self.key = key
        self.blocks = []
 
 def update(self, block, backdoor = None):
 assert len(block) == 16 or len(block) == 24 or len(block) == 32, "🚫 Block length should be 16,24,32"
        self.blocks.append(block)
        mid_state = xor(self.state, block) 
 if len(self.blocks) > 1:
 assert mid_state not in self.blocks, "🚫 Block repetition detected"
        self.state = xor(self.state, 
                         AES(mid_state, backdoor).
                         encrypt_block(self.key))

 def digest(self):
 return self.state

def blocks_length_check(blocks):
 if len(blocks) <= 1: return True
 return len(blocks[-1]) == len(blocks[0])

def main():
    key = bytes.fromhex(input('🔑: '))
 assert len(key) == 16, "Key length should be 16" 
 hash = HAeSH(key)
    blocks = []
 for _ in "HAeSH"[2:4]:
        block = bytes.fromhex(input(f"🥢[{_}]: "))
 hash.update(block, True) 
        blocks.append(block)
 if not blocks_length_check(blocks):
 print("🚫 Block length mismatch")
 return
        quit_option = input("🔚 Quit? (y/n): ")
 if quit_option == "y":
 break
 
 if hash.digest() == b'\x00' * 16:
 print("🔓 Success!") 
 print(f'🏁 {flag}')
 else:
 print("🔒 Failed!")

if __name__ == '__main__': 
    main()
```

### exp.py（作者 exp，含 7 轮 AES 的 decrypt_block 复刻）

```
"""
This is an exercise in secure symmetric-key encryption, implemented in pure
Python (no external libraries needed).

Original AES-128 implementation by Bo Zhu (http://about.bozhu.me) at 
https://github.com/bozhu/AES-Python . PKCS#7 padding, CBC mode, PKBDF2, HMAC,
byte array and string support added by me at https://github.com/boppreh/aes. 
Other block modes contributed by @righthandabacus.

Although this is an exercise, the `encrypt` and `decrypt` functions should
provide reasonable security to encrypted messages.
"""

import random

s_box = (
 0x63, 0x7C, 0x77, 0x7B, 0xF2, 0x6B, 0x6F, 0xC5, 0x30, 0x01, 0x67, 0x2B, 0xFE, 0xD7, 0xAB, 0x76,
 0xCA, 0x82, 0xC9, 0x7D, 0xFA, 0x59, 0x47, 0xF0, 0xAD, 0xD4, 0xA2, 0xAF, 0x9C, 0xA4, 0x72, 0xC0,
 0xB7, 0xFD, 0x93, 0x26, 0x36, 0x3F, 0xF7, 0xCC, 0x34, 0xA5, 0xE5, 0xF1, 0x71, 0xD8, 0x31, 0x15,
 0x04, 0xC7, 0x23, 0xC3, 0x18, 0x96, 0x05, 0x9A, 0x07, 0x12, 0x80, 0xE2, 0xEB, 0x27, 0xB2, 0x75,
 0x09, 0x83, 0x2C, 0x1A, 0x1B, 0x6E, 0x5A, 0xA0, 0x52, 0x3B, 0xD6, 0xB3, 0x29, 0xE3, 0x2F, 0x84,
 0x53, 0xD1, 0x00, 0xED, 0x20, 0xFC, 0xB1, 0x5B, 0x6A, 0xCB, 0xBE, 0x39, 0x4A, 0x4C, 0x58, 0xCF,
 0xD0, 0xEF, 0xAA, 0xFB, 0x43, 0x4D, 0x33, 0x85, 0x45, 0xF9, 0x02, 0x7F, 0x50, 0x3C, 0x9F, 0xA8,
 0x51, 0xA3, 0x40, 0x8F, 0x92, 0x9D, 0x38, 0xF5, 0xBC, 0xB6, 0xDA, 0x21, 0x10, 0xFF, 0xF3, 0xD2,
 0xCD, 0x0C, 0x13, 0xEC, 0x5F, 0x97, 0x44, 0x17, 0xC4, 0xA7, 0x7E, 0x3D, 0x64, 0x5D, 0x19, 0x73,
 0x60, 0x81, 0x4F, 0xDC, 0x22, 0x2A, 0x90, 0x88, 0x46, 0xEE, 0xB8, 0x14, 0xDE, 0x5E, 0x0B, 0xDB,
 0xE0, 0x32, 0x3A, 0x0A, 0x49, 0x06, 0x24, 0x5C, 0xC2, 0xD3, 0xAC, 0x62, 0x91, 0x95, 0xE4, 0x79,
 0xE7, 0xC8, 0x37, 0x6D, 0x8D, 0xD5, 0x4E, 0xA9, 0x6C, 0x56, 0xF4, 0xEA, 0x65, 0x7A, 0xAE, 0x08,
 0xBA, 0x78, 0x25, 0x2E, 0x1C, 0xA6, 0xB4, 0xC6, 0xE8, 0xDD, 0x74, 0x1F, 0x4B, 0xBD, 0x8B, 0x8A,
 0x70, 0x3E, 0xB5, 0x66, 0x48, 0x03, 0xF6, 0x0E, 0x61, 0x35, 0x57, 0xB9, 0x86, 0xC1, 0x1D, 0x9E,
 0xE1, 0xF8, 0x98, 0x11, 0x69, 0xD9, 0x8E, 0x94, 0x9B, 0x1E, 0x87, 0xE9, 0xCE, 0x55, 0x28, 0xDF,
 0x8C, 0xA1, 0x89, 0x0D, 0xBF, 0xE6, 0x42, 0x68, 0x41, 0x99, 0x2D, 0x0F, 0xB0, 0x54, 0xBB, 0x16,
)

inv_s_box = (
 0x52, 0x09, 0x6A, 0xD5, 0x30, 0x36, 0xA5, 0x38, 0xBF, 0x40, 0xA3, 0x9E, 0x81, 0xF3, 0xD7, 0xFB,
 0x7C, 0xE3, 0x39, 0x82, 0x9B, 0x2F, 0xFF, 0x87, 0x34, 0x8E, 0x43, 0x44, 0xC4, 0xDE, 0xE9, 0xCB,
 0x54, 0x7B, 0x94, 0x32, 0xA6, 0xC2, 0x23, 0x3D, 0xEE, 0x4C, 0x95, 0x0B, 0x42, 0xFA, 0xC3, 0x4E,
 0x08, 0x2E, 0xA1, 0x66, 0x28, 0xD9, 0x24, 0xB2, 0x76, 0x5B, 0xA2, 0x49, 0x6D, 0x8B, 0xD1, 0x25,
 0x72, 0xF8, 0xF6, 0x64, 0x86, 0x68, 0x98, 0x16, 0xD4, 0xA4, 0x5C, 0xCC, 0x5D, 0x65, 0xB6, 0x92,
 0x6C, 0x70, 0x48, 0x50, 0xFD, 0xED, 0xB9, 0xDA, 0x5E, 0x15, 0x46, 0x57, 0xA7, 0x8D, 0x9D, 0x84,
 0x90, 0xD8, 0xAB, 0x00, 0x8C, 0xBC, 0xD3, 0x0A, 0xF7, 0xE4, 0x58, 0x05, 0xB8, 0xB3, 0x45, 0x06,
 0xD0, 0x2C, 0x1E, 0x8F, 0xCA, 0x3F, 0x0F, 0x02, 0xC1, 0xAF, 0xBD, 0x03, 0x01, 0x13, 0x8A, 0x6B,
 0x3A, 0x91, 0x11, 0x41, 0x4F, 0x67, 0xDC, 0xEA, 0x97, 0xF2, 0xCF, 0xCE, 0xF0, 0xB4, 0xE6, 0x73,
 0x96, 0xAC, 0x74, 0x22, 0xE7, 0xAD, 0x35, 0x85, 0xE2, 0xF9, 0x37, 0xE8, 0x1C, 0x75, 0xDF, 0x6E,
 0x47, 0xF1, 0x1A, 0x71, 0x1D, 0x29, 0xC5, 0x89, 0x6F, 0xB7, 0x62, 0x0E, 0xAA, 0x18, 0xBE, 0x1B,
 0xFC, 0x56, 0x3E, 0x4B, 0xC6, 0xD2, 0x79, 0x20, 0x9A, 0xDB, 0xC0, 0xFE, 0x78, 0xCD, 0x5A, 0xF4,
 0x1F, 0xDD, 0xA8, 0x33, 0x88, 0x07, 0xC7, 0x31, 0xB1, 0x12, 0x10, 0x59, 0x27, 0x80, 0xEC, 0x5F,
 0x60, 0x51, 0x7F, 0xA9, 0x19, 0xB5, 0x4A, 0x0D, 0x2D, 0xE5, 0x7A, 0x9F, 0x93, 0xC9, 0x9C, 0xEF,
 0xA0, 0xE0, 0x3B, 0x4D, 0xAE, 0x2A, 0xF5, 0xB0, 0xC8, 0xEB, 0xBB, 0x3C, 0x83, 0x53, 0x99, 0x61,
 0x17, 0x2B, 0x04, 0x7E, 0xBA, 0x77, 0xD6, 0x26, 0xE1, 0x69, 0x14, 0x63, 0x55, 0x21, 0x0C, 0x7D,
)

def sub_bytes(s):
 for i in range(4):
 for j in range(4):
            s[i][j] = s_box[s[i][j]]

def inv_sub_bytes(s):
 for i in range(4):
 for j in range(4):
            s[i][j] = inv_s_box[s[i][j]]

def shift_rows(s):
    s[0][1], s[1][1], s[2][1], s[3][1] = s[1][1], s[2][1], s[3][1], s[0][1]
    s[0][2], s[1][2], s[2][2], s[3][2] = s[2][2], s[3][2], s[0][2], s[1][2]
    s[0][3], s[1][3], s[2][3], s[3][3] = s[3][3], s[0][3], s[1][3], s[2][3]

def inv_shift_rows(s):
    s[0][1], s[1][1], s[2][1], s[3][1] = s[3][1], s[0][1], s[1][1], s[2][1]
    s[0][2], s[1][2], s[2][2], s[3][2] = s[2][2], s[3][2], s[0][2], s[1][2]
    s[0][3], s[1][3], s[2][3], s[3][3] = s[1][3], s[2][3], s[3][3], s[0][3]

def add_round_key(s, k):
 for i in range(4):
 for j in range(4):
            s[i][j] ^= k[i][j]

xtime = lambda a: (((a << 1) ^ 0x1B) & 0xFF) if (a & 0x80) else (a << 1)

def mix_single_column(a):
 
    t = a[0] ^ a[1] ^ a[2] ^ a[3]
    u = a[0]
    a[0] ^= t ^ xtime(a[0] ^ a[1])
    a[1] ^= t ^ xtime(a[1] ^ a[2])
    a[2] ^= t ^ xtime(a[2] ^ a[3])
    a[3] ^= t ^ xtime(a[3] ^ u)

def mix_columns(s):
 for i in range(4):
        mix_single_column(s[i])

def inv_mix_columns(s):
 
 for i in range(4):
        u = xtime(xtime(s[i][0] ^ s[i][2]))
        v = xtime(xtime(s[i][1] ^ s[i][3]))
        s[i][0] ^= u
        s[i][1] ^= v
        s[i][2] ^= u
        s[i][3] ^= v

    mix_columns(s)

r_con = (
 0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40,
 0x80, 0x1B, 0x36, 0x6C, 0xD8, 0xAB, 0x4D, 0x9A,
 0x2F, 0x5E, 0xBC, 0x63, 0xC6, 0x97, 0x35, 0x6A,
 0xD4, 0xB3, 0x7D, 0xFA, 0xEF, 0xC5, 0x91, 0x39,
)

def bytes2matrix(text):
 """ Converts a 16-byte array into a 4x4 matrix.  """
 return [list(text[i:i+4]) for i in range(0, len(text), 4)]

def matrix2bytes(matrix):
 """ Converts a 4x4 matrix into a 16-byte array.  """
 return bytes(sum(matrix, []))

def xor_bytes(a, b):
 """ Returns a new byte array with the elements xor'ed. """
 return bytes(i^j for i, j in zip(a, b))

class AES:
 """
    Class for AES-128 encryption with CBC mode and PKCS#7.

    This is a raw implementation of AES, without key stretching or IV
    management. Unless you need that, please use `encrypt` and `decrypt`.
    """
    rounds_by_key_size = {16: 10, 24: 12, 32: 14}
 def __init__(self, master_key, backdoor = None):
 """
        Initializes the object with a given key.
        """
 assert len(master_key) in AES.rounds_by_key_size
        self.n_rounds = AES.rounds_by_key_size[len(master_key)]

 
 
 if backdoor is not None: 
            self.n_rounds = (self.n_rounds & 0b1010) - 1

        self._key_matrices = self._expand_key(master_key)

 def _expand_key(self, master_key):
 """
        Expands and returns a list of key matrices for the given master_key.
        """
 
        key_columns = bytes2matrix(master_key)
        iteration_size = len(master_key) // 4

        i = 1
 while len(key_columns) < (self.n_rounds + 1) * 4:
 
            word = list(key_columns[-1])

 
 if len(key_columns) % iteration_size == 0:
 
                word.append(word.pop(0))
 
                word = [s_box[b] for b in word]
 
                word[0] ^= r_con[i]
                i += 1
 elif len(master_key) == 32 and len(key_columns) % iteration_size == 4:
 
 
                word = [s_box[b] for b in word]

 
            word = xor_bytes(word, key_columns[-iteration_size])
            key_columns.append(word)

 
 return [key_columns[4*i : 4*(i+1)] for i in range(len(key_columns) // 4)]

 def encrypt_block(self, plaintext):
 """
        Encrypts a single block of 16 byte long plaintext.
        """
 assert len(plaintext) == 16
        operations = []

        operations.extend([
            (add_round_key, self._key_matrices[0])
        ])

 for i in range(1, self.n_rounds):
            operations.extend([
                (sub_bytes, ),
                (shift_rows, ),
                (mix_columns, ),
                (add_round_key, self._key_matrices[i])
            ])

        operations.extend([
            (sub_bytes, ),
            (shift_rows, ),
            (add_round_key, self._key_matrices[-1])
        ])
 
        self.operations = operations
        plain_state = bytes2matrix(plaintext)

 for operation, *args in self.operations:
            operation(plain_state, *args)

 return matrix2bytes(plain_state)

 def decrypt_block(self, ciphertext):
 """
        Encrypts a single block of 16 byte long plaintext.
        """
 assert len(ciphertext) == 16
 print(ciphertext)
        operations = []

        operations.extend([
            (add_round_key, self._key_matrices[-1])
        ])

 for i in range(1, self.n_rounds):
            operations.extend([
                (inv_shift_rows, ),
                (inv_sub_bytes, ),
                (add_round_key, self._key_matrices[self.n_rounds-i]),
                (inv_mix_columns,)
            ])

        operations.extend([
            (inv_shift_rows, ),
            (inv_sub_bytes, ),
            (add_round_key, self._key_matrices[0])
        ])
 
        self.operations = operations
        cipher_state = bytes2matrix(ciphertext)
 for operation, *args in self.operations:
            operation(cipher_state, *args)

 return matrix2bytes(cipher_state)
 
key = bytes.fromhex('00000000000000000000000000000000')
aes = AES(key,backdoor=True)
ciphertext = b"\x00"*16
m = aes.decrypt_block(ciphertext)
print(m.hex())
```

`aes.py`（8001 字节）是 boppreh/AES-Python 原版加后门，篇幅所限不在此重复，见原帖。

## flag

原 WP 未贴 flag 明文；解法完整。
