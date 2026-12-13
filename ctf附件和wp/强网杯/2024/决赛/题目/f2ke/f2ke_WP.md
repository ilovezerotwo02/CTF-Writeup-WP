---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: f2ke
方向: Crypto
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B, https://github.com/CTF-Archives/2024-qwbs8
抓取时间: 2026-12-13
完整度: 摘要
---

# f2ke（Crypto · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 Jeopardy 密码题，与 `fak1` 同一套 NTRU 实现（参数 `p, n, q, dg, df = 3, 117, 1091, 35, 37`），
但交互改成 `(n + 3) // 2` 轮，**每一轮都重新 `genKeys()`** 并同时打印 `c.list()` 与 `pk.list()`，
`timeout = 70`。目标同样是猜出 `secret`。

## 分析

与 `fak1` 同一套 NTRU 实现（`ntru.sage` 参数不变：`p, n, q, dg, df = 3, 117, 1091, 35, 37`），
差别在交互结构：

- 轮数变成 `(n + 3) // 2`；
- **每一轮都重新 `genKeys()`** 生成 `pk` / `sk`，并把 `c.list()` 与 `pk.list()` 一起打印；
- `timeout = 70`。

## 利用 / 解题步骤

作者标注为 **unsolved**，原帖只贴了 `task.py`，没有给出解法。因此本文只保留题目源码与结构说明，
不臆测攻击路径。可按 `fak1` 的差分思路观察：由于每轮 `pk` 与 `secret` 都会换新，跨轮差分不再成立；
但同一轮内同时暴露 `c` 与 `pk`，若每轮只做一次查询，则 `C = pk * r + Secret + M`，
`Secret` 在轮间保持不变、`pk` 已知，理论上可把多轮的 `pk_i * r_i` 差异叠加做格约减，
这一点原帖未展开，未验证，不作为结论。

## exp / 脚本

### task.py（题目源码）

```
from sage.all import *
from Crypto.Util.number import long_to_bytes
import os
import signal

def _handle_timeout(signum, frame):
 raise TimeoutError('function timeout')

timeout = 70
signal.signal(signal.SIGALRM, _handle_timeout)
signal.alarm(timeout)

load("ntru.sage")
p,n,q,dg,df = 3,117,1091,35,37

def Game():
    secret = os.urandom(23)
    secretpoly = MsgtoPoly(secret)
 print("Welcome to f2ke. You can send some message to me. Have fun!")
    msgs = [[0 for _ in range(116)]]

 for _ in range((n + 3) // 2):
 while True:
            pk,sk = genKeys()
 try:
 1 / pk
 break
 except:
 pass
        msg = [round(int(i,16) % 3329) for i in input("Give me a list of message (hex):").split(" ")]
 if len(msg) != 116 or (msg in msgs):
 print("You bad!")
 return
        msgs.append(msg)
        m = secretpoly + QR([round(i / 3329 * q) for i in msg])
        c = encrypt(pk,m)
 try:
 assert m == decrypt(sk,c)
 except:
 print("You bad!!")
 return
 print(c.list())
 print(pk.list())

 if long_to_bytes(int(input("You wanner say something? :"), 16)) == secret:
 print(flag)
 print("You good!")
 else:
 print("OK, bye bye~") 

Game()
```

## flag

未解，原帖无 flag。
