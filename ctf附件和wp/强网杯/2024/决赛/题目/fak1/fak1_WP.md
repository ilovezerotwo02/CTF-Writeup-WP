---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: fak1
方向: Crypto
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B, https://github.com/CTF-Archives/2024-qwbs8
抓取时间: 2026-12-13
完整度: 完整
---

# fak1（Crypto · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 Jeopardy 密码题，NTRU 格密码。附件 `ntru.sage` 参数
`p, n, q, dg, df = 3, 117, 1091, 35, 37`，环为 `Zmod(q)[x]/(x^n + 1)` 与 `Zmod(p)[x]/(x^n + 1)`；
`pk = p * g * f_q`，`encrypt(pk, m) = pk * r + m`。

`task.py`：每轮给出 `pk`，选手提交 **10 组共 116 项**的 hex 消息（不得重复、长度必须 116），
服务端按 `m = secretPoly + QR([round(i / 3329 * q) for i in msg])` 加密并回 `c.list()`；
最后要求猜出 `secret`（`os.urandom(23)`）。

## 分析

NTRU 格密码。`ntru.sage` 参数：

```python
p, n, q, dg, df = 3, 117, 1091, 35, 37
R.<x> = PolynomialRing(Zmod(q))
RR.<xx> = PolynomialRing(Zmod(p))
QR = R.quotient(x ** n + 1)
QRR = RR.quotient(xx ** n + 1)
```

`randomPoly(d)` 造 (d+1) 个 1、d 个 −1、其余 0，再 shuffle 5~10 次；`genKeys` 里 `pk = QR(p * g * f_q)`；
`encrypt(pk, m) = pk * r + m`；`MsgtoPoly` 用 `msg.digits(p)`，并把大于 p/2 的系数减 p。

`task.py`：每轮先给 `pk`，然后收 **10 组 116 项** hex 消息（不得重复，长度必须 116），
每项按 `round(int(i, 16) % 3329)` 处理，明文多项式 `m = secretPoly + QR([round(i / 3329 * q) for i in msg])`，
返回 `c.list()`；最后要求猜出 `secret`（`secret = os.urandom(23)`）。

## 利用 / 解题步骤

核心是同一 `pk`、同一 `secret` 下做差分消元：

```
C_i = pk * r_i + m_i
m_i = Secret + M_i
C_i - C_j = pk * (r_i - r_j) + (M_i - M_j)
=> (r_i - r_j) = ((C_i - C_j) - (M_i - M_j)) * pk^{-1}
```

`r` 的系数只取 {−1, 0, 1}，于是差值也只在 {−2, −1, 0, 1, 2}：

- 差为 `0`：可能是 `0 - 0` 也可能是 `1 - 1`，**不确定**；
- 差为 `1`：只能是 `1 - 0`，可定 `r_i = 1`；
- 差为 `-1`：只能是 `0 - 1`，可定 `r_i = 0`。

拿 9 组（其余 9 个 `C_j`）去比，绝大多数位置都能被定下来，剩下的少数位用后续消息补齐。
恢复出 `r0` 后，`secret_poly = C0 - M0 - r0 * pk`；把系数里的 `1090`（即 `q - 1`）映射回 `2`，
按 3 进制还原字节：`secret += int(3 ** i * int(secret_num[i]))`。

原题远程 `47.94.85.95:30833`；服务端首行提示串是 `Welcome to nntru...`。

## exp / 脚本

### ntru.sage（题目源码）

```
import random
from Crypto.Util.number import bytes_to_long,long_to_bytes

p,n,q,dg,df = 3,117,1091,35,37
R.<x> = PolynomialRing(Zmod(q))
RR.<xx> = PolynomialRing(Zmod(p))
QR = R.quotient(x ^ n + 1)
QRR = RR.quotient(xx ^ n + 1)
flag = b"flag{*******************************************}"

def balancemodlist(List,p):
 for i in range(len(List)):
 if int(List[i]) > p / 2:
 List[i] = int(List[i]) - p
 return List

def randomPoly(d = 0):
 if d == 0:
        poly = QR([random.randint(0,1) for _ in range(n)])
 else:
        L_0 = [0] * (n - 2 * d - 1)
        L_1 = (d + 1) * [1]
        L_2 = d * [-1]
        L = L_0 + L_1 + L_2
 for i in range(randint(5,10)):
            random.shuffle(L)
        poly = QR(L)
 return poly

def genPrivKey():
 while True:
        poly = randomPoly(df)
 try:
            poly_q = (1 / QR(poly))
            poly_p = (1 / QRR(RR(balancemodlist(poly.list(),q))))   
 break
 except:
 pass
 return poly, poly_q, poly_p

def MsgtoPoly(msg):
    msg = Integer(bytes_to_long(msg))
    m = msg.digits(p)
 for i in range(len(m)):
 if m[i] > p / 2:
            m[i] -= p
 return QR(m)

def genKeys():
    f, f_q, f_p = genPrivKey()
    g = randomPoly(dg)
    pk = QR(p * g * f_q)
    sk = (f,f_q,f_p,g)
 return pk,sk

def encrypt(pk, m):
    r = randomPoly()
 return pk * r + m

def decrypt(sk,c):
    f,_,f_p,_ = sk
    m = QR(balancemodlist((QRR(balancemodlist((f * c).list(),q)) * f_p).list(),p))
 return m
```

### task.py（题目源码）

```
from sage.all import *
from Crypto.Util.number import long_to_bytes
import os
import signal

def _handle_timeout(signum, frame):
 raise TimeoutError('function timeout')

timeout = 60
signal.signal(signal.SIGALRM, _handle_timeout)
signal.alarm(timeout)

load("ntru.sage")
p,n,q,dg,df = 3,117,1091,35,37

cs = []
def Game():
 while True:
        pk,sk = genKeys()
 try:
 1 / pk
 print(pk.list())
 break
 except:
 pass
 
    secret = os.urandom(23)
    secretPoly = MsgtoPoly(secret)
 print("Welcome to fak1. You can send some message to me. Have fun!")
    msgs = [[0 for _ in range(116)]]

 for _ in range(10):
        msg = [round(int(i,16) % 3329) for i in input("Give me a list of message (hex):").split(" ")]
 if len(msg) != 116 or (msg in msgs):
 print("You bad!")
 return
        msgs.append(msg)
        m = secretPoly + QR([round(i / 3329 * q) for i in msg])
        c = encrypt(pk,m)
 try:
 assert m == decrypt(sk,c)
 except:
 print("You bad!!")
 return
 print(c.list())

 if long_to_bytes(int(input("You wanner say something? :"), 16)) == secret:
 print(flag)
 print("You good!")
 else:
 print("OK, bye bye~") 

Game()
```

### 作者 orig 说明

```
当ri - rj = 0的时候，有可能为0-0，也有可能1-1
当ri - rj = 1的时候，只可能是1-0，这样可以确定ri是1
当ri - rj = -1的时候，只可能是0-1，这样可以确定ri是0
```

### 本地测试 exp

```
from Crypto.Util.number import *
from random import *
from pwn import *
import os

p,n,q,dg,df = 3,117,1091,35,37
R.<x> = PolynomialRing(Zmod(q))
RR.<xx> = PolynomialRing(Zmod(p))
QR = R.quotient(x ^ n + 1)
QRR = RR.quotient(xx ^ n + 1)

while True:
    pk,sk = genKeys()
 try:
 1 / pk
 
 break
 except:
 pass
 
secret = os.urandom(23)
secretPoly = MsgtoPoly(secret)
print(f"secret = {secret}")

input_msgs = [[randint(0, 1) for _ in range(116)] for i in range(10)]
msgs = [QR([round(int(i) / 3329 * q) for i in msg]) for msg in msgs]
Cs = [encrypt(pk,secretPoly + m) for m in msgs]

Tmp = []
C0 = Cs[0]
M0 = msgs[0]
for i in range(1,10):
    t = ((C0 - Cs[i]) - (M0 - msgs[i])) * pk^(-1)
    Tmp.append(t)
 
r0 = ['?' for i in range(117)]
for tmp in Tmp:
    t = tmp.list()
 for i in range(len(t)):
 if t[i] == 1:
            r0[i] = 1
 if t[i] == 1090:
            r0[i] = 0
r0 = QRR(r0)
secret_poly = C0 - M0 - r0*pk
s = secret_poly.list()
ss = []

for i in s:
 if(i == 1090):
        ss.append(2)
 else:
        ss.append(i)
secret = 0
for i in range(len(ss)):
    secret += int(3^i*int(ss[i]))
 
print(long_to_bytes(secret))
```

### 远程 exp

```
from Crypto.Util.number import *
from random import *
from pwn import *

p,n,q,dg,df = 3,117,1091,35,37
R.<x> = PolynomialRing(Zmod(q))
RR.<xx> = PolynomialRing(Zmod(p))
QR = R.quotient(x ^ n + 1)
QRR = RR.quotient(xx ^ n + 1)

input_msgs = [[randint(0, 1) for _ in range(116)] for i in range(10)]
send_msgs = [" ".join([hex(i)[2:].zfill(2) for i in msg]) for msg in input_msgs]

sh = remote("47.94.85.95",30833)
pk = eval(sh.recvline().strip().decode())
pk = QRR(pk)
sh.recvuntil(b"Welcome to nntru. You can send some message to me. Have fun!")
Cs = []
for i in range(10):
    sh.recvuntil(b"Give me a list of message (hex):")
    sh.sendline(send_msgs[i].encode())
    c = QRR(eval(sh.recvline().strip().decode()))
    Cs.append(c)

TMP = []
C0 = Cs[0]
M0 = msgs[0]
for i in range(1,10):
    t = ((C0 - Cs[i]) - (M0 - msgs[i])) * pk^(-1)
    TMP.append(t)
 
r0 = ['?' for i in range(117)]
for tmp in TMP:
    t = tmp.list()
 for i in range(len(t)):
 if t[i] == 1:
            r0[i] = 1
 if t[i] == 1090:
            r0[i] = 0
r0 = QRR(r0)

secret_poly = C0 - M0 - r0*pk
secret_num = []

for i in secret_poly.list():
 if i == 1090:                   
        secret_num.append(2)
 else:
        secret_num.append(i)
 
secret = 0
for i in range(len(secret_num)):
    secret += int(3^i*int(secret_num[i]))

sh.recvuntil(b"You wanner say something? :")
sh.sendline(hex(secret)[2:].encode())
print(sh.recvline().strip().decode())
```

## flag

原 WP 未贴 flag 明文；解法完整。
