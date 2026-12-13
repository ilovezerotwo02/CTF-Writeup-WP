---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: Signin
方向: Crypto
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B, https://github.com/CTF-Archives/2024-qwbs8
抓取时间: 2026-12-13
完整度: 摘要
---

# Signin（Crypto · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 Jeopardy 密码题。secp256k1 上手写 ECDSA
（`p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F`，基点 `G = (gx, gy)`，阶 `order`）。

`sign` 除 `r, s` 外**额外返回 `k.bit_length()`**；私钥为
`secret_key = bytes_to_long(urandom(27) + b"qwbs8")`；交互上限 `count = 678`。
`msg == b"qwbs8_send_flag_to_me"` 时 `sign` 拒绝，但 `verify` 该消息成功即给 flag。

## 分析

secp256k1 上手写的 ECDSA（`p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F`，
基点 `G = (gx, gy)`，阶 `order`），`sign` 除 `r, s` 外**额外返回 `k.bit_length()`**（泄漏 nonce 的位长）。
私钥构造为 `secret_key = bytes_to_long(urandom(27) + b"qwbs8")`，交互上限 `count = 678`。
`msg == b"qwbs8_send_flag_to_me"` 时 `sign` 拒绝签名，但 `verify` 该消息成功即给 flag。

## 利用 / 解题步骤

作者标注为 **unsolved**，原帖只贴 `task.py`。泄漏 `k.bit_length()` 属于典型的 nonce 部分信息泄漏（HNP / 格攻击）入口，
但作者未给出可行构造，本文不臆测具体格参数与脚本。

## exp / 脚本

### task.py（题目源码）

```
from hashlib import sha256
from Crypto.Util.number import inverse, bytes_to_long
from random import randint
from os import urandom
from secret import flag
import signal

p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
a = 0
b = 7
gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
order = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

zero = (0, 0)
G = (gx, gy)

def add(p1, p2):
 if p1 == zero:
 return p2
 if p2 == zero:
 return p1
    (p1x, p1y), (p2x, p2y) = p1, p2
 if p1x == p2x and (p1y != p2y or p1y == 0):
 return zero
 if p1x == p2x:
        tmp = (3 * p1x * p1x + a) * inverse(2 * p1y, p) % p
 else:
        tmp = (p2y - p1y) * inverse(p2x - p1x, p) % p
    x = (tmp * tmp - p1x - p2x) % p
    y = (tmp * (p1x - x) - p1y) % p
 return (int(x), int(y))

def mul(n, p):
    r = zero
    tmp = p
 while 0 < n:
 if n & 1 == 1:
            r = add(r, tmp)
        n, tmp = n >> 1, add(tmp, tmp)
 return r

def sign(msg, q, d, G):
    z = int(sha256(msg).hexdigest(), 16)
 while True:
        k = randint(1, q - 1)
        P = mul(k, G)
        r = P[0]
        s = inverse(k, q) * (z + r * d) % q
 if r != 0 and s != 0:
 return r, s, k.bit_length()

def verify(sig, msg, q, G, Q):
    r, s = sig
 print(r, s)
 if r == 0 or s == 0:
 return False
    z = int(sha256(msg).hexdigest(), 16)
    u1 = z * inverse(s, q) % q
    u2 = r * inverse(s, q) % q
    P = add(mul(u1, G), mul(u2, Q))
 return P[0] == r

signal.alarm(240)
menu = \
'''
1.sign
2.verify
3.exit
'''

secret_key = bytes_to_long(urandom(27) + b"qwbs8")
Q = mul(secret_key, G)

count = 678
for i in range(count):
 print(menu)
    op = int(input(">").strip())
 if op == 1:
        msg = input("msg: ").strip().encode()
 if msg == b"qwbs8_send_flag_to_me":
 print("another msg plz.")
 else:
            r, s, kbits = sign(msg, order, secret_key, G)
 print(r, s, kbits)
 elif op == 2:
        msg = input("msg: ").strip().encode()
        ur = int(input("r: ").strip())
        us = int(input("s: ").strip())
        sig = (ur, us)
 if verify(sig, msg, order, G, Q):
 if msg == b"qwbs8_send_flag_to_me":
 print(flag)
 else:
 print(True)
 else:
 print("malformed signature.")
 else:
        exit(0)
```

## flag

未解，原帖无 flag。
