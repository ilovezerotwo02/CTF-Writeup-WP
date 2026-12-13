---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: b1ock
方向: Crypto
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B, https://github.com/CTF-Archives/2024-qwbs8
抓取时间: 2026-12-13
完整度: 摘要
---

# b1ock（Crypto · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 Jeopardy 密码题。附件 `des.py`（纯 Python DES）与 `server.py`。

`DES(master_key, rounds=16, backdoor=None)` 在 `backdoor` 非空时
`R.seed(backdoor); operations = R.choices(operations, k=len(operations))` ——
用 seed 随机打乱 16 轮运算的顺序。

`server.py`：先 `_test()` 自检（16 轮正常模式与 `Crypto.Cipher.DES` 一致、`backdoor=0xdeadbeef` 时结果不同），
再读 `seed = int(input())`、生成 `key = urandom(8)`、用 `DES(key, rounds=48, backdoor=seed)`，
给出 `c0 = E(m0)`，之后可多次加密任意 `m`（不得等于 `m0`），猜中 `m0` 给 flag。

## 分析

`des.py` 是纯 Python DES 实现（`S_BOXES`、`IP`、`FP`、`PC1`、`PC2`、`SHIFTS`、`E`、`P` 全套），
外加后门：

```python
def __init__(self, master_key, rounds=16, backdoor=None):
    ...
    if backdoor:
        R.seed(backdoor)
        operations = R.choices(operations, k=len(operations))
```

即用 `seed = backdoor` 去**随机打乱 16 轮运算的排列顺序**。

`server.py` 先用 `_test()` 自检（16 轮正常模式与 `Crypto.Cipher.DES` 结果一致、`backdoor=0xdeadbeef` 时结果不同，
说明后门生效），然后 `seed = int(input())`、`key = urandom(8)`、`DES(key, rounds=48, backdoor=seed)`，
先给 `c0 = E(m0)`，之后可多次加密任意 `m`（不得等于 `m0`），猜中 `m0` 给 flag。

## 利用 / 解题步骤

作者标注为 **unsolved**，原帖只贴 `des.py` 与 `server.py`。题意清楚（已知明文 oracle 反推重置后的运算排列），
但作者未给构造，本文不臆测。

## exp / 脚本

### des.py（题目源码，含 backdoor 打乱逻辑）

```
import random

S_BOXES = [
 
    [
        [14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
        [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
        [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
        [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13]
    ],
 
    [
        [15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
        [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
        [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15],
        [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9]
    ],
 
    [
        [10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8],
        [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
        [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7],
        [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]
    ],
 
    [
        [7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
        [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
        [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4],
        [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14]
    ],
 
    [
        [2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9],
        [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
        [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14],
        [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3]
    ],
 
    [
        [12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11],
        [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
        [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6],
        [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13]
    ],
 
    [
        [4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
        [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
        [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2],
        [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12]
    ],
 
    [
        [13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7],
        [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
        [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8],
        [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11]
    ]
]

IP = [58, 50, 42, 34, 26, 18, 10, 2,
 60, 52, 44, 36, 28, 20, 12, 4,
 62, 54, 46, 38, 30, 22, 14, 6,
 64, 56, 48, 40, 32, 24, 16, 8,
 57, 49, 41, 33, 25, 17, 9, 1,
 59, 51, 43, 35, 27, 19, 11, 3,
 61, 53, 45, 37, 29, 21, 13, 5,
 63, 55, 47, 39, 31, 23, 15, 7]

FP = [40, 8, 48, 16, 56, 24, 64, 32,
 39, 7, 47, 15, 55, 23, 63, 31,
 38, 6, 46, 14, 54, 22, 62, 30,
 37, 5, 45, 13, 53, 21, 61, 29,
 36, 4, 44, 12, 52, 20, 60, 28,
 35, 3, 43, 11, 51, 19, 59, 27,
 34, 2, 42, 10, 50, 18, 58, 26,
 33, 1, 41, 9, 49, 17, 57, 25]

PC1 = [57, 49, 41, 33, 25, 17, 9,
 1, 58, 50, 42, 34, 26, 18,
 10, 2, 59, 51, 43, 35, 27,
 19, 11, 3, 60, 52, 44, 36,
 63, 55, 47, 39, 31, 23, 15,
 7, 62, 54, 46, 38, 30, 22,
 14, 6, 61, 53, 45, 37, 29,
 21, 13, 5, 28, 20, 12, 4]

PC2 = [14, 17, 11, 24, 1, 5,
 3, 28, 15, 6, 21, 10,
 23, 19, 12, 4, 26, 8,
 16, 7, 27, 20, 13, 2,
 41, 52, 31, 37, 47, 55,
 30, 40, 51, 45, 33, 48,
 44, 49, 39, 56, 34, 53,
 46, 42, 50, 36, 29, 32]

SHIFTS = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]

E = [32, 1, 2, 3, 4, 5,
 4, 5, 6, 7, 8, 9,
 8, 9, 10, 11, 12, 13,
 12, 13, 14, 15, 16, 17,
 16, 17, 18, 19, 20, 21,
 20, 21, 22, 23, 24, 25,
 24, 25, 26, 27, 28, 29,
 28, 29, 30, 31, 32, 1]

P = [16, 7, 20, 21, 29, 12, 28, 17,
 1, 15, 23, 26, 5, 18, 31, 10,
 2, 8, 24, 14, 32, 27, 3, 9,
 19, 13, 30, 6, 22, 11, 4, 25]

def _initial_permutate(block):
 
 return ''.join(block[i-1] for i in IP)

def _final_permutate(block):
 
 return ''.join(block[i-1] for i in FP)

def _exchange_blocks(block):
 
 return block[32:64] + block[:32]

def _pbox_permutate(block):
 
 return block[0:64] + "".join(block[64:].zfill(32)[i-1] for i in P).zfill(32)

def _sbox_permutate(block):
 
    l, r, x = block[0:32], block[32:64], block[64:].zfill(48)
 
    output = ''
 for i in range(8):
        chunk = x[i*6:(i+1)*6]
        row = int(chunk[0] + chunk[5], 2)
        col = int(chunk[1:5], 2)
        output += bin(S_BOXES[i][row][col])[2:].zfill(4)
 return l + r + output

def _add_round_key(block, key):
 
    l, r, er = block[0:32], block[32:64], block[64:].zfill(48)
 return l + r + bin(int(er, 2) ^ key)[2:].zfill(48)

def _extend_block(block):
 
    l, r = block[0:32], block[32:64] 
 return l + r + ''.join(r[i-1] for i in E)

def _xor_blocks(block):
 
    l, r, rr = block[0:32], block[32:64], block[64:96].zfill(32) 
 return bin(int(l,2) ^ int(rr,2))[2:].zfill(32) +  r

class DES:
 def __init__(self, master_key, rounds=16, backdoor = None):
        R = random.Random()

        self.rounds = rounds
        self._subkeys = self._expand_key(master_key)
 
        operations = []
        operations.extend([
                (_initial_permutate, ), 
        ])
 
 for i in range(self.rounds):
            operations.extend([ 
                (_extend_block, ),
                (_add_round_key, self._subkeys[i]),
                (_sbox_permutate, ),
                (_pbox_permutate, ),
                (_xor_blocks, ),
                (_exchange_blocks, ),
        ])

 
        operations.extend([
                (_exchange_blocks, ),
                (_final_permutate, ),
        ])

 
 if backdoor:
            R.seed(backdoor)
            operations = R.choices(operations, k = len(operations)) 

        self.operations = operations
 

 def _expand_key(self, master_key):
        key_bin = bin(int.from_bytes(master_key, 'big'))[2:].zfill(64)
 
 
        key = ''.join([key_bin[i - 1] for i in PC1])
 
 
        c = key[:28]
        d = key[28:]
 
        subkeys = [] 
 
 for i in range(16):
 
            c = c[SHIFTS[i]:] + c[:SHIFTS[i]]
            d = d[SHIFTS[i]:] + d[:SHIFTS[i]]
 
 
            cd = c + d
 
 
            subkey = ''.join([cd[i - 1] for i in PC2])
            subkeys.append(int(subkey,2))

 for i in range(16, self.rounds):
            subkeys.append(subkeys[i % 16])
 
 return subkeys[:self.rounds]
 
 def encrypt_block(self, plaintext):
 assert len(plaintext) == 8
 
        state = bin(int.from_bytes(plaintext, 'big'))[2:].zfill(64) 
 
 for operation, *args in self.operations: 
            state = operation(state, *args)
 
 return int(state[:64],2).to_bytes(8, 'big')
```

### server.py（题目源码）

```
import os
import signal
from Crypto.Cipher import DES as pyDES

from des import DES  

def _handle_timeout(signum, frame):
 raise TimeoutError('function timeout')

def _test():
    key = os.urandom(8)
    des = pyDES.new(key, pyDES.MODE_ECB)
    mydes = DES(key, rounds=16)
    mydes_backdoored = DES(key, rounds=16, backdoor = 0xdeadbeef)
 for _ in range(200):
        plaintext = os.urandom(8)
        ciphertext = des.encrypt(plaintext) 
 assert (mydes.encrypt_block(plaintext) == ciphertext) 
 assert (mydes_backdoored.encrypt_block(plaintext) != ciphertext) 

def main():  
    seed = int(input('🌱 '))
    key = os.urandom(8)

    cipher = DES(key, rounds = 48, backdoor = seed)
    m0 = os.urandom(8)
    c0 = cipher.encrypt_block(m0)
 print(f'🤐 {c0.hex()}')

 for _ in "🥵 You Only Live Once!"[0]:
        m = bytes.fromhex(input('💬 '))
 if m == m0: 
 print(f'🏁 {flag}')
            exit()
        c = cipher.encrypt_block(m)
 print(f'🤫 {c.hex()}')

if __name__ == '__main__':
    _test()
    main()
```

## flag

未解，原帖无 flag。
