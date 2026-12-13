---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: ECRandom_game
方向: Crypto
来源: https://github.com/CTF-Archives/2024-qwbs8, https://blog.s1um4i.com/2024-QWBCTF
抓取时间: 2026-12-13
完整度: 完整
---

# ECRandom_game（Crypto · 强网杯 2024 初赛）

## 题面

> easy密码游戏

## 分析

题干只说「easy密码游戏」，实际是 **MT19937 状态恢复 + 椭圆曲线离散对数** 的组合题：服务端用 MT19937 生成随机数，并用 ECC（`E: y² = x³ + 12x + 17 over GF(p)`）把随机数「包装」后下发；玩家要预测下一次随机数。

题目说「不要超过 1500 次」，但**没有实际 check**，所以可以直接发 1700 次来多收集数据。

S1uM4i 的脚本分三段：

1. `gao_1`：先在 `Zmod(p)` 上建曲线，取 `n = E.order()`，从 `n` 里除掉小因子 `[2,19,197,769,4787,9341]` 得到 `n1`，选一个 order 为 `n` 的点 `G` 再乘 `n1`，保证落在小子群里；随后 500 次循环里用固定 msg 头部与 `c >> (119*8)` 异或、`E.lift_x(ZZ(t1))` 恢复点、`P_ = d*Q_`（`d = 65537`）做 4 轮迭代生成 `r`，最后 `r = G.discrete_log(Q)` 收集随机数。

2. `gao_new_state1`：MT19937 逆向——`inverse_right_mask` / `inverse_left_mask` / `extract_number` / `recover` 恢复内部 state，再按 `i = 32 + index - 20`、`y = (states[i] & 0x80000000) + (states[(i+1)%624] & 0x7fffffff)`、`z = (y>>1) ^ states[(i+397)%624]`（`y` 奇数再异或 `0x9908b0df`）预测下一批。

3. `gao_2`：发 1700（超限也无校验），循环 1248 次读 `Gx/Px` 发 `1`，从服务端回显 `Wrong number!!!,Here is your right number ` 里取 `int(line) >> 1` 作为泄漏位，再克隆 MT19937 求解。

脚本还引用了外部仓库 `MT19937-Symbolic-Execution-and-Solver-master/source`（`from MT19937 import MT19937, MT19937_symbolic`）。

## exp（S1uM4i，完整）

```
from z3 import *
from pwn import *
from Crypto.Util.number import *
from sage.all import *
from tqdm import trange
import itertools
from hashlib import sha256
from recoverseed import pure_mt_solver, mt_gen_sol, timeit, random_seed
from sage.groups.generic import bsgs

def next_prime(x):
 if x % 2 == 0:
        x += 1
 else:
        x += 2
 while True:
 if isPrime(x):
 return x
        x += 2

class Gao:
 def __init__(self) -> None:
 
        self.conn = remote('39.106.63.28', 24605)
        self.randnums = []
        self.new_state = None
        self.new_state1 = None
 
 def gao_sha(self):
        self.conn.recvuntil("b'")
        chall = self.conn.recvline().strip().decode()[:-1]
        part2, ans = chall[12:28], chall[-64:]
 print('FUCK SHA')
 for part1 in itertools.product(string.ascii_letters + string.digits, repeat=4):
            part1 = ''.join(part1)
 if sha256((part1+part2).encode()).hexdigest() == ans:
 print('FUCK SHA OK')
                self.conn.sendlineafter('Give me XXXX: ', part1)
 break
 else:
 raise Exception("FUCK SHA GG")

 def recv_var(self, var_name):
        self.conn.recvuntil(f'{var_name} = ')
 return eval(self.conn.recvline())

 def gao_1(self):
 
        p = 1458880324263435354653143896004668444118812509492335930192912734252582506251
 
        self.conn.sendlineafter('250<p.bit_length()\n', str(p))
        E = EllipticCurve(Zmod(p), [12, 17])
        n = E.order()
        n1 = n // prod([2, 19, 197, 769, 4787, 9341])
 while True:
            G = E.random_point()
 if G.order() == n:
 break
        G = n1 * G
 print(f'{G = }')
        self.conn.sendlineafter('random_point G:\n', f'{G.xy()[0]} {G.xy()[1]}')
        heading = b'My secret is a random saying of phrase,As below :'
        msg = bytes_to_long(heading)
 print("FUCK 1")
 for fuck in trange(500):
            c = self.recv_var('c')
            P = self.recv_var('P')
            Q = self.recv_var('Q')
            num = (c >> (119 * 8)) ^ msg
            num %= 2 ** (1344 - 119 * 8) 
            t1 = num >> (48)
            t1 = t1 % (2**250) 
            d = 65537
            Q_ = E.lift_x(ZZ(t1))
            P_ = d * Q_
            state = ZZ(P_.xy()[0])
            P, Q = map(E, (P, Q))
            r = 0
 for i in range(4):
                t = int((state * Q).xy()[0])
                r = r << 250 | t
                state = int((state * P).xy()[0])
            trailing = (c ^ r) % 2**(119 * 8)
            trailing = long_to_bytes(trailing)
            self.conn.sendlineafter('Enter m:\n', heading + trailing)
            res = self.conn.recvline()
 assert b'Right' in res

 
            r = G.discrete_log(Q)
            self.randnums.append(r)
 
 def gao_new_state1(self):
 def inverse_right_mask(res, shift, mask=0xffffffff, bits=32):
            tmp = res
 for i in range(bits // shift):
                tmp = res ^ tmp >> shift & mask
 return tmp

 def inverse_left_mask(res, shift, mask=0xffffffff, bits=32):
            tmp = res
 for i in range(bits // shift):
                tmp = res ^ tmp << shift & mask
 return tmp

 def extract_number(y):
            y = y ^ y >> 11
            y = y ^ y << 7 & 2636928640
            y = y ^ y << 15 & 4022730752
            y = y ^ y >> 18
 return y&0xffffffff

 def recover(y):
            y = inverse_right_mask(y,18)
            y = inverse_left_mask(y,15,4022730752)
            y = inverse_left_mask(y,7,2636928640)
            y = inverse_right_mask(y,11)
 return y&0xffffffff

        states = list(map(recover, self.randnums))
        states2 = []

 for index in range(50):
            i = 32 + index - 20
            y = (states[i] & 0x80000000) + (states[(i + 1) % 624] & 0x7fffffff)
            z = (y >> 1) ^ states[(i + 397) % 624]

 if y % 2 != 0:
                z = z ^ 0x9908b0df
            states2.append(z)
 
        randnums2 = list(map(extract_number, states2))
        self.new_state1 = sum(randnums2)
 print(f'{self.new_state1 = }')
 

 def gao_2(self):
        self.conn.sendlineafter(b'Enter a number that does not exceed 1500', b'1700')
        leak = []
 for _ in trange(1248):
            Gx = self.conn.recvline().strip()
            Px = self.conn.recvline().strip()
            self.conn.sendline(b'1')
            self.conn.recvuntil(b'Wrong number!!!,Here is your right number ')
            leak.append(int(self.conn.recvline().strip())>>1)
 import sys
        sys.path.append('./MT19937-Symbolic-Execution-and-Solver-master/source')
 from MT19937 import MT19937, MT19937_symbolic
        rng_clone = MT19937(state_from_data = (leak, 24))
        outputs = [rng_clone() for _ in range(624)]
 for _ in range(1248 - 624):
            rng_clone()
 for _ in range(1700 - 1248):
            Gx = self.conn.recvline().strip()
            Px = self.conn.recvline().strip()
            self.conn.sendline(str(rng_clone() >> (32-25)).encode())
 from recoverseed import exact_seed_recovery
        seed = exact_seed_recovery(outputs)
        self.new_state = seed
 
 def gao_3(self):
 import random
        random.seed(self.new_state)
        iv_num = 0
 for _ in range(2000):
            iv_num += random.getrandbits(32)
        self.conn.sendline(str(self.new_state1).encode())
        self.conn.sendline(str(iv_num).encode())
 
 def gao(self):
        self.gao_sha()
        self.gao_1()
        self.gao_new_state1()
        self.gao_2()
        self.gao_3()
        self.conn.interactive()

if __name__ == '__main__':
    g = Gao()
    g.gao()
```


## flag

公开题解中未见 flag 明文。
