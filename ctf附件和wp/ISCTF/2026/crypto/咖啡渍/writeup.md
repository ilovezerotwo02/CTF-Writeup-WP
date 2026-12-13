# ISCTF 2026 — Crypto「咖啡渍」Writeup

## Flag

```
ISCTF{Sh4m1r_p1us_crC_f1nd_th3_st41n}
```

## 系统说明（卡背）

- Shamir (3,5)：`f(x) = s + a1·x + a2·x² mod p`，卡号即 x；
- 卡面 `code = (y << 16) | crc16(y)`，y 为 33 字节大端，code 35 字节；
- CRC16-CCITT：poly `0x1021`，init `0xFFFF`，不反射、不异或输出（即 CRC-16/CCITT-FALSE）；
- s 直接作为 AES-256-GCM 密钥，nonce = `058cde5733e93327d8ef98d9`，AAD = `BlueShark-Access-v3`。

## 1. 校验三张卡

```
卡3  crc 计算 0x78d5  卡面 0x78d5  ✓
卡2  crc 计算 0x6e88  卡面 0x2912  ✗   ← 咖啡渍
卡1  crc 计算 0x4152  卡面 0x4152  ✓
```

(3,5) 门限需要 3 份，只有 2 份好的，必须把 2 号卡修好。

## 2. 修复 2 号卡

有两道校验可以用：

1. **CRC16**：候选 y 的 CRC 必须等于卡面末尾 `0x2912`（假设 CRC 本身没被弄脏）；
2. **AES-GCM tag**：用 (1, y1)、(2, y2')、(3, y3) 拉格朗日插值出 s，GCM 认证通过才算对。

先试「单字节损坏」：33 × 256 = 8448 个候选，CRC 先筛掉绝大部分，剩下的再用 GCM 验证。第一轮就命中：

```
第 12 字节：0x5a → 0xbe
```

## 3. 拉格朗日插值求 s

在 x = 0 处插值：

```
s = Σ y_i · Π_{j≠i} (−x_j) / (x_i − x_j)  mod p
```

## 解题脚本

```python
from Crypto.Cipher import AES

def crc16(b):
    c = 0xFFFF
    for x in b:
        c ^= x << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c

p = 231584178474632390847141970017375815706539969331281128078915168015826259280381
cards = {
    3: "01a29b6f31bee0471e353dde7dd9bfbb7f7402bae9de868ab326f9f4c270c74fe278d5",
    2: "014a3e45f795d582802453e55a5d20324c7b8da7cdcb174b807b9b248a27cf05b52912",
    1: "00c5d74138f3626fa8100e14c93342bedb60ca788161291d4f1b85212c87c2d48e4152",
}
nonce = bytes.fromhex("058cde5733e93327d8ef98d9"); aad = b"BlueShark-Access-v3"
ct  = bytes.fromhex("d9ea81923b123293c20d768cdec6d52ffec711c92e99d09f881036b22d639d32da459a9f10")
tag = bytes.fromhex("029c65818d91c4079fa62df1b06afe00")
Y = {x: int.from_bytes(bytes.fromhex(h)[:33], "big") for x, h in cards.items()}

def secret(pts):
    s = 0
    for xi, yi in pts:
        num = den = 1
        for xj, _ in pts:
            if xj != xi:
                num = num * (-xj) % p; den = den * (xi - xj) % p
        s = (s + yi * num * pow(den, -1, p)) % p
    return s

def try_key(s):
    if s >= 1 << 256: return None
    try:
        a = AES.new(s.to_bytes(32, "big"), AES.MODE_GCM, nonce=nonce); a.update(aad)
        return a.decrypt_and_verify(ct, tag)
    except ValueError:
        return None

b = bytearray(bytes.fromhex(cards[2])[:33]); crc = 0x2912
for i in range(33):
    orig = b[i]
    for v in range(256):
        b[i] = v
        if crc16(b) == crc:
            r = try_key(secret([(1, Y[1]), (2, int.from_bytes(b, "big")), (3, Y[3])]))
            if r: print(i, hex(orig), "->", hex(v), r)
    b[i] = orig
```

输出：

```
12 0x5a -> 0xbe b'ISCTF{Sh4m1r_p1us_crC_f1nd_th3_st41n}'
```

## 要点

- CRC16 只有 16 bit，单独用时单字节错误空间（8448）里会有误报，所以要配合 GCM tag 做最终确认；
- 如果单字节没找到，下一步是双字节（约 3500 万候选，CRC 筛完剩约 530 个再验 GCM），或者考虑 CRC 本身被污染。
