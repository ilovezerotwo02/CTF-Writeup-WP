---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: electronic_game
方向: Crypto
来源: https://github.com/CTF-Archives/2024-qwbs8, https://blog.s1um4i.com/2024-QWBCTF
抓取时间: 2026-12-13
完整度: 完整
---

# electronic_game（Crypto · 强网杯 2024 初赛）

## 题面

> After finishing traditional cigarettes, let's try vaping some electronic cigarettes.

## 分析

本题是 `homomor_game` 的升级版（题干：*After finishing traditional cigarettes, let's try vaping some electronic cigarettes.*），同样基于同态加密，但参数更大：脚本里用 `q = 333337`、`n = 128`、`beta = 333`、`chance = 111`，`polyns = beta // chance = 333`，`bound = 106`。

S1uM4i 的解法核心是**迹（trace）分布判别**：

- 连上靶机拿到扩展域定义多项式 `F`，构造 `GFy = GF(q**n, "y", modulus=F)`；
- 采样 333 次，每次算 `trace = sample.trace() % q`，`trace > q//2` 时用 `q - trace` 归一；
- 判据 `queries.append(trace <= 85000)`，最后 `sum(queries) > 2` 判为 True（另有 `cnt == 1` 且 `sum < 170000` 的边界条件）；
- 按判据发 `1` / `0`，服务端回 `Correct guess` 计一次，累计 >100 次后读 flag。

`BOUND = 0.0532 * beta * n ** 2` 是脚本里的界，用来区分两个分布。

## exp（S1uM4i）

```
from pwn import *
from sage.all import *
from Crypto.Util.number import bytes_to_long
from base64 import b64decode

def decode(encoded_str, q, R):
    decoded_bytes = b64decode(encoded_str)
    integer = bytes_to_long(decoded_bytes)
    coefficients = []
 while integer > 0:
        coefficients.append(integer % q)
        integer //= q
 return R(coefficients)

q = 333337
n = 128
beta = 333
chance = 111
polyns = beta//chance
bound  = 106
R = PolynomialRing(GF(q),'x')

for __ in range(100):
 
    r = remote('47.94.226.70', int(38937))
    r.recvuntil(b'F: ')
    F = r.recvline().strip().decode()
    F = decode(F, q, R)
 print(F)

    ccc = 0

    GFy = GF(q**n, "y", modulus=F)
    BOUND = 0.0532 * beta * n**2
 for _ in range(chance):
        A = []
 for i in range(polyns):
            tmp = r.recvuntil(b': ')
            f = r.recvline().strip().decode()
            f = decode(f, q, R)
            A.append(GFy(f))
 assert len(A) == polyns
 
        samples = A
        queries = []
 for sample in samples:
            trace = int(sample.trace() % q)
 

 if int(trace) - q // 2 < 0:
 
                queries.append(trace<=85000)
 else:
 
                queries.append(q - trace<=85000)

 if any(_>125000 for _ in queries):
                result = False

            cnt = sum(_>100000 for _ in queries)
 if cnt == 1 and sum(queries) < 170000:
                result = True

 
 
 
 
 
            result = sum(queries) > 2
 
        sendval = str(1 if result else 0).encode()
        r.sendline(sendval)
        msg = r.recvline()
 
 if b'Correct guess' in msg:
            ccc += 1

 if ccc > 100:
 print('!'*50)
 print(ccc)
 print('BOUND:', BOUND)
 
    msg = r.recvuntil(b'flag')
 if b'smart' in msg:
 print(r.recvline())
 print(r.recvline())
 break
    r.close()
 print()
```


## flag

公开题解中未见 flag 明文。
