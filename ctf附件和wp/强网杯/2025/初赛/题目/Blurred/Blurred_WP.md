---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: Blurred
方向: Crypto
来源: https://blog.wm-team.cn/index.php/archives/87/, https://dexterjie.github.io/2025/10/20/2025%E5%BC%BA%E7%BD%91%E6%9D%AF/, https://lst4r-max.github.io/2025/11/08/强网杯 2025 wp/
抓取时间: 2026-12-13
完整度: 完整
---

# Blurred / Crypto

## 题面
> Sometimes the simplest details are the most crucial.

## 分析

题目在 NTRU 商环上做文章：`R = Zmod(q)[x]/(x^n + 1)`，`q = 1342261`，`n = 1031`。密钥采样：

```python
def sample(rand):
    return (rand.getrandbits(1) - rand.getrandbits(1)) * (rand.getrandbits(1) - rand.getrandbits(1))
```

即 `f, g1, g2` 都是 ±1 / 0 组成的极短多项式，且**取 0 的概率更大**，所以它们比「均匀 ±1」更贴近 0。

服务端每轮给一对公钥 `(h1, h2)`，要求判断它是「GenNTRU 正常生成」还是「另一种生成（coin=1）」——判断对就得到一个 bit。收满比特后恢复 Python `MT19937`，重放随机流，用 `SHA256(str(getrandbits(256)))` 派生 AES key 解 flag。

### 关键观察：把 x = -1 代入
在商环里代入 `x = -1`，`x^n + 1` 在 n 为奇数时变 0，于是多项式退化成整数求值 `h(-1)`，而由

```
h = f^{-1} * g   (mod q)
```

可以推出 `h(-1) * f(-1) ≡ g(-1) (mod q)`。由于 `f(-1)`、`g(-1)` 都是由极短系数求和而来，取值很小，因此**枚举一个小范围内的乘数 i，检查 `i*h(-1) mod q`、`i*h2(-1) mod q` 是否都落在一个很小的绝对值范围内**，就能判定 coin。

W&M 的实际判定脚本（不造格，纯枚举，稳定且快）：

```python
q = 1342261
n = 1031
PR = PolynomialRing(Zmod(q), "x")
Q = PR.quotient(x**n + 1)

def judge(h1, h2):
    t1 = int(h1.lift() % (x + 1))
    t2 = int(h2.lift() % (x + 1))
    mark = 1
    for i in list(range(-200, 0)) + list(range(1, 200)):
        tt1 = (t1 * i) % q
        tt2 = (t2 * i) % q
        if min(tt1, q - tt1) < 100 and min(tt2, q - tt2) < 100:
            mark = 0          # 判为 GenNTRU (coin = 0)
            break
    return mark
```

阈值取 100 时 GenNTRU 与另一种情况完美区分；DexterJie 记录自己赛中把阈值取成 20 导致误判、必须一个字都不错才能过（「存在一个 bit 错误就无法求解，正确率必须 100%」）。

### 收比特 → 打 MT
交互 20000 次（需要 19968 bit）：

```python
re.sendline(b'1')
re.recvuntil(b'Hints:')
pk = re.recvline().split(b'] [')
pk1 = Q(eval(pk[0] + b']'.decode()))   # 实际解析按题目输出格式
pk2 = Q(eval(pk[1]))
```
然后把每个 bit 累加进列表，用 `gf2bv.LinearSystem([32]*624)` 恢复 MT state（注意补 `mt[0] ^ 0x80000000`），再：

1. 重放 19968 次 `getrandbits(1)`（因为每轮 coin 就是一次 `getrandbits(1)`）；
2. `key = SHA256(str(getrandbits(256)).encode()).digest()`；
3. `AES.new(key, AES.MODE_ECB).decrypt(flag_ct)`。

W&M 用的是自研库 `from Pwn4Sage.pwn import *`；Lst4r 用 `gf2bv` + 自写 `exp1/exp2` 两段（接收 + 打 MT）。

## 脚本
`judge.py`（coin 判定）、`exp.py`（收 20000 bit + gf2bv 恢复 MT + AES 解密）。

## flag
公开题解未给出最终 flag 明文（各队均只贴出解题流程与脚本）。

## 备注
- 出题人同时把 q 调大，使「随机的 f/g 恰好很小」的概率可忽略，判定才成立。
- 本题初赛分值榜第 5（334 分，nese.team 统计）。
