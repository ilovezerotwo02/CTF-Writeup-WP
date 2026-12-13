---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: Shopping
方向: Crypto
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B, https://github.com/CTF-Archives/2024-qwbs8
抓取时间: 2026-12-13
完整度: 完整
---

# Shopping（Crypto · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 Jeopardy 密码题。`task.py` 每局生成一个 64 位素数 `p` 与 30 位随机偏移 `delta`，
`q = next_prime(p + delta)`、`N = p * q`，给 27 枚金币、共 20 轮。

交互菜单：

1. 买房 —— `space` 取 1..10，扣 `space * 5` 金币，`ls = [0] * space`；
2. 运算 —— 输入 `a b c`（`.` 分隔），`op` ∈ `+ - * // % root`，内部 `exec(f'{a}={b}{op}{c}')`，
   `root` 走 `iroot(b, c)[0]`，扣币 1 / 3 / 5；
3. 检查 —— 遍历 `ls`，若 `i > 1 and i < N and N % i == 0` 则 `success += 1`。

目标：用有限的 `+ - % // * iroot` 操作把 `N` 分解，攒够 `success` 拿 flag。

## 分析

线下赛 Jeopardy 的密码题，`task.py` 每局随机生成一个 64 位素数 `p`，再叠加一个 30 位随机偏移 `delta`，
`q = next_prime(p + delta)`、`N = p * q`，初始金币 27，共 20 轮。

菜单三件事：

1. 买房：`space` 取 1..10，扣 `space * 5` 金币，把 `ls` 重置成 `[0] * space`；
2. 运算：输入 `a b c`（用 `.` 分割），`op` ∈ `['+','-','*','//','%','root']`，实现是 `exec(f'{a}={b}{op}{c}')`，
   `root` 走 `iroot(b, c)[0]`；扣币 1 / 3 / 5；
3. 检查：遍历 `ls`，若 `1 < i < N` 且 `N % i == 0` 则 `success += 1`，攒够即给 flag。

漏洞在于「检查」只看 `ls` 里的元素能否整除 `N`，而 `N` 和 `q` 都是可以直接用表达式访问的 Python 对象属性；
同时 `//` 是整数除法，`p + delta` 里那个 30 位的 `delta` 会被直接抹掉，于是 `N // q == p`。

## 利用 / 解题步骤

每轮固定三步：

1. `choice = 1`，`space = 1`（花 5 币，`ls = [0]`）；
2. `choice = 2`，`op = //`，表达式 `ls[0].N.q` —— 先取 `ls[0]`（整数 0）上的属性拿到全局 `N`、再取 `q`，
   实际执行 `0 = N // q`，得到精确的 `p`，随后 `N % p == 0` 必然成立；
3. `choice = 3` 检查通过。

27 币足够跑完 20 轮（每轮 5 + 1 = 6 币，实际只需前几轮攒够 success）。原题远程 `47.94.85.95:28743`。

## exp / 脚本

### task.py（题目源码）

```
from secret import flag
from Crypto.Util.number import *
from gmpy2 import *

def next_prime(x):
 while not isPrime(x):
        x += 1
 return x

success = 0

for i in range(20):
    coins = 27
    space = 0
    p = getPrime(64)
    delta = getRandomNBitInteger(30)
    q = next_prime(p + delta)
    N = p*q
 print("Welcome to my supermarket\n")
 while coins > 0:
        choice = input('give me your choice\n')
 if choice == '1':
            space = int(input("What size of house would you like to purchase?\n"))
 assert 1 <= space <= 10
            ls = [0] * space
            coins -= space * 5
 print(f'{coins} coins left\n')
 elif choice == '2':
            op = input()
 assert op in ['+', '-', '*', '//', '%', 'root']
            a, b, c= input().split('.')
 try:
 if op == 'root':
 exec(f'{a}=iroot({b},{c})[0]')
 else:
 exec(f'{a}={b}{op}{c}')
 except:exit
 if op in '+-':
                coins -= 1
 elif op in '*//%':
                coins -= 3
 else:
                coins -= 5
 print(f'{coins} coins left\n')

 elif choice == '3':
            state = 0
 print("One coin to check\n")
            coins -= 1
 print("You must have decorated a beautiful house.\n")
 assert coins >= 0
 for i in ls:
 if i > 1 and i < N and N%i == 0:
                    success += 1
                    state = 1
 print(f'wonderful!, still {coins} coins left\n')
 break
 if state:
 break

if success == 20:
 print(f'Congratulations! Here is your flag:{flag}\n')
```

### exp.py（作者 exp）

```
from pwn import *

sh = remote("47.94.85.95",28743)

for i in range(20):
    sh.recvuntil(b"give me your choice")
    sh.sendline(b"1")
    sh.recvuntil(b"What size of house would you like to purchase?")
    sh.sendline(b"1")
    sh.recvuntil(b"give me your choice")
    sh.sendline(b"2")
    sh.sendline(b"//")
    sh.sendline(b"ls[0].N.q")
    sh.recvuntil(b"give me your choice")
    sh.sendline(b"3")
sh.interactive()
```

## flag

原 WP 未贴出 flag 明文（线下赛 flag 由现场平台下发）。解法已完整可复现。
