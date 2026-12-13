---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: sk
方向: Crypto
来源: https://blog.wm-team.cn/index.php/archives/87/, https://dexterjie.github.io/2025/10/20/2025%E5%BC%BA%E7%BD%91%E6%9D%AF/, https://lst4r-max.github.io/2025/11/08/强网杯 2025 wp/
抓取时间: 2026-12-13
完整度: 完整
---

# sk / Crypto

## 题面
> nc 47.104.146.31 7777

## 分析

### 协议
题目自定义了一个 2×3 矩阵版的类 ElGamal：

```python
def encrypt(pk, pt):
    P, Q, p = pk
    pt = bytes_to_long(pt)
    PP = 0
    QQ = 0
    for i in range(2):
        for j in range(3):
            PP += P[i][j] * (u[i] * pt ** j % p)      # u 为随机小量
            QQ += Q[i][j] * (u[i] * pt ** j % p)
```

私钥是一对 2×3 矩阵 `P, Q`（元素 520 bit），`p` 为素数；`u_i` 是每轮的随机量，使得 `u_i * pt^j % p` 大约 256 bit。服务端给出 `(P, Q, p)` 与 `(PP, QQ)`，要求恢复明文 `pt`；恢复成功后再用服务端给的另一组 sk/pk 加密同一个 `pt` 提交，校验 `pt == ticket` 就给 flag。

### 关键点：随机量比矩阵元素小得多
`u_i * pt^j % p` 只有约 256 bit，而 `P[i][j]` 是 520 bit。于是 `PP`、`QQ` 是「大系数 × 小未知量」的线性组合 —— 标准的**小根/格**场景。

两条公开路线：

1. **cuso（coppersmith 小根）**：对 `PP` 关于未知量 `x_i = u_i*pt^j % p` 求小根（Lst4r 走这条，指出「P、Q 元素 520 bit，而 u*pt**j%p 为 256 bit，可以用 cuso 对 u*pt**j%p 进行求解」）。
2. **造格 LLL**（W&M）：把 `PP`、`QQ` 拼成 8×8 的 `block_matrix`，后两列各乘 `2^1000` 放大权重：

```python
def solvem(P, Q, PP, QQ, p, bits=256):
    M = block_matrix([
        [matrix(P + [PP]).T * 2**1000, matrix(Q + [QQ]).T * 2**1000, 1]
    ])
    L = M.LLL()
    for U in L.rows():
        # U[3], U[4], U[5] 对应 pt^0, pt^1, pt^2 的比例
        if U[4] == 0 or U[3] == 0 or U[5] == 0:
            continue
        if (U[4] / U[3] - U[5] / U[4]) % p == 0:
            r = U[4] / U[3]
            return int(r) % p
    return None
```

拿到 `pt` 之后：

```python
pk2, sk2 = server_gives_new_keypair()
ct = encrypt(pk2, long_to_bytes(pt))
send(ct)      # 服务端比较 pt == ticket -> 给 flag
```

### 一个细节
W&M 在 LLL 之后对 `m[:,-1] *= 2**256` 做了缩放（因为 `pt^j` 的量级随 j 增长），并逐个候选校验 `(U[4]/U[3] - U[5]/U[4]) % p == 0` 才接受。

## 脚本
`exp.sage`（W&M 的 solvem + 提交）。

## flag
公开题解未给出最终 flag 明文。

## 备注
- 赛中 remote：`47.104.146.31:7777`，W&M WP 里记录了一次性 token `icq7f5964acc4a3cf14f31a55df4ae9e`（对方的会话 token，非 flag）。
- DexterJie 也独立走了同一条「小量 → 格」的思路，说明这是预期解。
