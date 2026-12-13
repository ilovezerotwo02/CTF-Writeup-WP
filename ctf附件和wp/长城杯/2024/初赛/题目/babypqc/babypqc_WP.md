---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: babypqc
方向: 密码学
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、附件 babypqc/task.py 与 dilithium/ 源码
抓取时间: 2026-12-13
完整度: 摘要
---

# babypqc · 长城杯 2024 初赛

## 题面

> delta beta tau

- 解出数：2
- 分值：477

题面三个希腊字母正对应脚本里的三个参数：`delta = 1184`、`beta = 256`、`tau = 704`。

## 附件

`babypqc.zip`（41,976 B），解包后：

| 路径 | 大小 |
| --- | --- |
| `babypqc/task.py` | 5,252 B |
| `babypqc/dilithium/libpqcrystals_dilithium2_ref.so` | 74,336 B |
| `babypqc/dilithium/sign.c` | 5,947 B |
| `babypqc/dilithium/poly.c` | 15,822 B |
| `babypqc/dilithium/fips202.c` | 14,287 B |
| `babypqc/dilithium/ntt.c` | 3,672 B |
| `babypqc/dilithium/packing.c` | 3,652 B |
| `babypqc/dilithium/polyvec.c` | 4,963 B |
| `babypqc/dilithium/rounding.c` | 1,030 B |
| `babypqc/dilithium/reduce.c` | 437 B |
| `babypqc/dilithium/randombytes.c` | 1,483 B |
| `babypqc/dilithium/symmetric-shake.c` | 662 B |
| `babypqc/dilithium/*.h` | params.h / poly.h / polyvec.h / api.h / config.h / fips202.h / packing.h / randombytes.h / reduce.h / rounding.h / symmetric.h / sign.h / ntt.h |

即 CRYSTALS-Dilithium2 的官方参考实现 + 一道封装它的交互题。

## 分析

本题只有 2 队解出，公开题解未检索到。以下分析基于附件 `task.py` 的真实源码。

### 题目结构

`task.py` 用 `ctypes` 加载 dilithium 参考实现：

```python
pk_buf = ctypes.c_buffer(1312)     # Dilithium2 pk 长度
sk_buf = ctypes.c_buffer(2560)     # Dilithium2 sk 长度
Q = 8380417                        # Dilithium 模数
N = 256                            # 多项式次数
# SIGNLEN = 2420
```

### 服务端初始化（`handle()`）

```python
delta = 1184
beta  = 256
tau   = 704
self.m = getrandbits(beta)              # 256 bit 的挑战目标
p = self.generate_prime(delta)          # 1184 bit 素数
q = self.generate_prime(delta)          # 1184 bit 素数
N = [p * q]
ROUND = 25
for _ in range(ROUND):
    d = getrandbits(704)                # 704 bit 的 d
    N.append((p + d) * (q + d))         # 共 26 个模数
```

`generate_prime(BITS)` 的构造很特殊：

```python
def generate_prime(self, BITS):
    a = getrandbits(BITS)
    b = a << 282          # 左移 282 位
    c = nextprime(b)
    return c
```

`p`、`q` 都是「某个 1184 bit 随机数左移 282 位后的下一个素数」——**低 282 位几乎全为 0（只有 nextprime 的微小扰动）**。这是核心可利用点：`p`、`q` 的高位结构相同，26 个模数共享同一对 `p,q`，靠近似公因子攻击（Howgrave-Graham approximate common divisor）能恢复 `p` 或 `d`。

### 泄露（`get_sk()` + `H`）

从 `sk_buf` 里 unpack 出 Dilithium 私钥分量 `s1`、`s2`（各 4×256，展平成 1024 维向量），然后生成 1250 个模 `Q` 的线性型：

```python
H = []
for i in range(ROUND * ROUND):          # 25 * 25 = 625 轮
    tmp = np.array(self.generate_coefs(32, 1024))   # 32 bit 系数的 1024 维向量
    H.append(int(tmp.dot(s1) % Q))
    tmp = np.array(self.generate_coefs(32, 1024))
    H.append(int(tmp.dot(s2) % Q))
```

**1250 个 `s1`/`s2` 的模 Q 线性型被直接输出**，构成 2048 未知数、1250 方程的 LWE 型系统（模数 `Q = 8380417`，系数 32 bit）。配合 Dilithium 私钥系数的强约束（`s1`、`s2` 的系数取值在 `[-η, η]`，Dilithium2 的 `η = 4`，每个系数只有 9 种可能），这是**小系数求解 / 格 CVP** 问题。

### 验签环节（真正的考点）

```python
m = int(self.recvline("m: "))                     # 服务端给一个消息
signature = self.dilithium.sign_message(long_to_bytes(m))   # 用真私钥签
num = self.generate_coefs(4, 1)[0]                # getrandbits(4)，取值 0..15
signatures = ast.literal_eval(self.recvline("signatures: ")) # 客户端提交一组签名字节串
assert len(list(set(signatures))) == len(signatures)         # 必须互不相同
answers = sum([self.dilithium.verify_sign(
        long_to_bytes(self.m),
        bytes.fromhex(sinature.zfill(len(signature) + len(signature) % 2)))
    for sinature in signatures])
if answers == num:
    # 读 flag.txt
```

要点：

- 服务端**先**用它自己的私钥对 `m` 签一次，得到 `signature`，但只把 `m` 发给客户端，`signature` 不给。
- 客户端要提交一组**互不相同**的签名字节串（hex），服务端逐个用 `pqcrystals_dilithium2_ref_open` 验签，统计通过个数。
- 只有当「验签通过个数」**恰好等于** `num`（0..15 的随机数）时才给 flag。

于是本题的数学任务是：**在不知道私钥的前提下伪造出恰好 `num` 个能通过 Dilithium2 验签的签名**。`num` 是 0..15 随机，覆盖所有情况需要能造出 0～15 中任一数量的伪造签名。

可行性来自两点：

1. **`s1/s2` 已被 1250 个线性型泄露** → 恢复后可直接用 dilithium 参考实现自己签名，并对签名字节串做随机扰动（改 `c`、`z` 的不同部分），使部分签名仍通过验签、部分不通过，从而精确凑出 `num` 个通过。
2. `bytes.fromhex(...).zfill(...)` 只补齐偶数长度，对任意 hex 串都接受；`assert len(set(...)) == len(...)` 要求字符串互不相同 —— 每个伪造串改一个字节即可满足。

`answers == num` 而不是 `>= num`，意味着必须**精确控制**通过个数，最稳的做法是用恢复出的私钥生成本地签名后，对等价改写（不影响验签的字节）与故意破坏（影响验签的字节）做组合，凑出目标数量。

本题完整攻击脚本与 flag 未在公开渠道检索到。

## 解题步骤

1. 阅读 `task.py`，抓住三个关键：`generate_prime` 的 1184 bit + `<<282` 结构、26 个共 `p,q` 的模数 `N`、1250 个 `s1/s2` 模 `Q` 线性型。
2. 对 `N[0..25]` 做近似公因子攻击（Howgrave-Graham ACD / LLL），恢复 `p`（或直接恢复 `d`）。26 个模数共享同一 `p`，冗余足够。
3. 用恢复的 `p` 反推 `q`，进而得到 `d` 的候选集合。
4. 用 1250 个线性型 `H` + 系数矩阵（`generate_coefs(32,1024)` 的随机系数）构造格，求 `s1`、`s2`（Dilithium2 的 `η=4`，系数只有 9 种取值，属小系数 CVP）。
5. 把恢复的 `s1`、`s2` 塞回 `sk_buf`（或直接调用 `pqcrystals_dilithium2_ref_signature`），对服务端给的 `m` 签名。
6. 按 `num` 精确构造 `num` 个能过验签、且互不相同的 hex 串（对真签名做不影响验签的等价改写，或改 `c`/`z` 的冗余位）。
7. 把这些串以 Python list 字面量格式发给服务端，通过 `answers == num` 判定，拿 flag。

> 该题仅 2 队解出，**公开题解未检索到**。上述步骤为基于附件源码的推导，未经真实环境验证，故 `完整度` 标为「摘要」。

## Flag

未获取。

公开题解未检索到，附件中也不含 flag（`task.py` 只读服务端的 `flag.txt`）。

## 参考

- 题面基准：https://github.com/CTF-Archives/2024-CCB-CISCN-Quals
- 附件：`题目/babypqc/attachments/babypqc.zip` → `babypqc/task.py`、`babypqc/dilithium/*`
- CRYSTALS-Dilithium 参考实现：https://github.com/pq-crystals/dilithium
