# ISCTF 2026 — Crypto「签名的余音」Writeup

## Flag

```
ISCTF{0c561797f5855cf8a12d592e46a6d47c}
```

✅ 远端 `110.42.47.164:28225` 验证通过后返回的真 flag。

> 注意区分两样东西：
> - 附件里拼出来的 `ISCTF{Th1s_1sn0t_tHe_eNd1nG}` 是「签名细节」里的内容（`flag1` 用作私钥 `d`、`flag2` 用作消息片段），**不是**提交平台的 flag；
> - 真正的 flag 要用恢复出的私钥，连上远端、提交一份合法签名、让验证者通过，服务器才吐给你。

## 附件 `encrypt.sage`

**encrypt1（RSA，用来藏私钥 d = flag1）**：`e = 65537`，`p > q`，给出

```
hint1 = (p³ − q³) // n
```

**encrypt2（椭圆曲线签名，泄露了签名细节）**：NIST **P-384** 曲线（题面写 SM2，参数其实是 P-384），

```
d = bytes_to_long(flag1)          # 私钥
m = bytes_to_long(flag2)          # 被签消息
k = getPrime(30)                  # nonce 只有 30 bit
r = (k·G).x mod n
s = k⁻¹ · (m + d·r) mod n         # ← 这是 ECDSA 的签名式
```

## 第一步：由 hint1 分解 n1，拿到私钥 d = flag1

令 `q = n/p`，则 `F(p) = (p³ − (n/p)³)/n` 关于 p 严格递增，对 `F(p) = hint1` 二分即可逼近 p。误差 `dF/dp ≈ 3p/q > 3`，floor 只丢掉 <1 的部分，所以近似值离真实 p 只差个位数，附近搜 `n % p == 0` 即可。

解 RSA 得 `flag1 = b'ISCTF{Th1s_1s'`，它就是签名私钥 `d = bytes_to_long(flag1)`。

## 第二步（本地验证用）：30 bit nonce → BSGS 求 m = flag2

附件给了一组签名 `(r, s)`。已知 `r < p`，把 r 当作 R 的横坐标反解纵坐标（P-384 有 `p ≡ 3 mod 4`，`y = rhs^((p+1)/4)`），得 `R = ±k·G`。`k < 2³⁰`，用 Baby-step Giant-step（步长 2¹⁵，只比横坐标即可覆盖 ±R）求出 `k = 647442581`，再算

```
m = s·k − d·r  mod n   →   flag2 = b'n0t_tHe_eNd1nG}'
```

至此附件里的「签名细节」全部还原（`flag1`、`flag2`、私钥 `d`、nonce `k`）。

## 第三步：连远端，让一份签名通过验证

```
nc 110.42.47.164 28225
```

服务器给出 P-384 的参数和一个公钥 `Q`，并声明 `e = flag1 + flag2`，然后要你交一份合法签名：

```
[+] Welcome to SM2 Signature Verification Challenge
p = ...  a = ...  b = ...  G = (...)  n = ...
Q = (0x84e3f529..., 0x0ac849b3...)
e = flag1 + flag2
[*] Please give me a valid signature (s, r)
S =
```

摸协议踩的三个坑：

1. **私钥能直接用**：本地算 `d·G`，**正好等于远端的 `Q`** —— 远端用的就是我们恢复的私钥。于是不用做任何伪造，直接正常签名即可。
2. **输入格式**：`S =` 处要**一次性**输入 `s,r`（服务器 `s, r = ...` 解包；只发一个数会报 `cannot unpack non-iterable int object`）。
3. **验证算法是 ECDSA，不是 SM2**：先按标题的 SM2 验证式 `r == (e + x1) mod n` 签，怎么试都返回 `r != X_x mod n`。这句报错对应的其实是 **ECDSA 验证**：

   ```
   w = s⁻¹ mod n
   X = (e·w)·G + (r·w)·Q
   通过当且仅当 r == X.x mod n
   ```

   和附件里 `s = k⁻¹(m + d·r)` 的 ECDSA 签名式一致。换成 ECDSA 签名后立刻通过。
4. **e 的编码**：`e = flag1 + flag2` 是两段**字节拼接**后再 `bytes_to_long`，即 `bytes_to_long(flag1 + flag2)`（不是整数相加、也不是只取 flag2）。

### 签名脚本（核心）

```python
import socket
from Crypto.Util.number import bytes_to_long as b2l

# --- P-384 参数（略，与远端一致）---
# add(), mul() 为自写椭圆曲线点加/标量乘

f1 = b'ISCTF{Th1s_1s'; f2 = b'n0t_tHe_eNd1nG}'
d  = b2l(f1)                      # 私钥 = flag1
Q  = mul(d, G)                    # 本地验证： == 远端 Q ✓
e  = b2l(f1 + f2)                 # e = bytes_to_long(flag1 + flag2)

def ecdsa_sign(e):                # 标准 ECDSA 签名
    k = 0xA11CE0FF1CE12345        # 已知 d，nonce 随便取
    R = mul(k, G); r = R[0] % n
    s = (pow(k, -1, n) * (e + r*d)) % n
    return r, s

r, s = ecdsa_sign(e)

S = socket.socket(); S.connect(("110.42.47.164", 28225))
# 读到 "S =" 提示后：
S.sendall(f"{s},{r}".encode() + b"\n")   # 一行内交 s,r
print(S.recv(4096).decode())
```

服务器回：

```
[+] Signature verified!
ISCTF{0c561797f5855cf8a12d592e46a6d47c}
```

## 要点

- `(p³ − q³)//n` 这类单调的「和/差型」提示，直接二分就能分解 n；
- ECDSA nonce 只有 30 bit 时，BSGS 约 2¹⁵ 次点加即可恢复；
- 远端标题写「SM2」但验证实为 ECDSA，以报错 `r != X_x mod n` 的形式暴露 —— 按附件真实的签名式（ECDSA）签，并用拼接编码的 `e`，即可通过。
