---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: check-little
方向: Crypto
来源: https://raw.githubusercontent.com/jiegec/ctf-writeups/master/docs/2025-10-18-qiangwangbei-quals-2025/check-little.md, https://cn-sec.com/archives/4597169.html, https://cn-sec.com/archives/4597026.html, https://blog.wm-team.cn/index.php/archives/87/, https://lst4r-max.github.io/2025/11/08/强网杯 2025 wp/
抓取时间: 2026-12-13
完整度: 完整
---

# check-little / Crypto

## 题面
> e好像很小，是不是有关呢？

## 题目代码（`submit/task.py`）

```python
from Crypto.Util.number import *
from Crypto.Util.Padding import pad
from Crypto.Cipher import AES
import os

flag, key = open('secret').read().split('\n')

e = 3

while 1:
    p = getPrime(1024)
    q = getPrime(1024)
    phi = (p - 1) * (q - 1)
    if phi % e != 0:
        break
N = p * q
c = pow(key, e, N)

iv = os.urandom(16)
ciphertext = AES.new(key=long_to_bytes(key)[:16], iv=iv, mode=AES.MODE_CBC).encrypt(pad(flag.encode(), 16)).hex()
```

即：1024 位 p/q，`e = 3`，`c = key^3 mod N`，key 是十进制大整数，取前 16 字节做 AES-CBC 密钥加密 flag。

## 分析

第一反应一定是「低加密指数」：试 `iroot(c + i*N, 3)` 或 Coppersmith 求 `x^3 - c ≡ 0 (mod N)` 的小根 —— 都不成立（jiegec 也是先走了这条路）。

**突破口是 `gcd(c, N) != 1`**：因为 key 本身可能和 p、q 有公因子（`c = key^3 mod N`，而 N 的因子被 key 携带时就暴露了）。直接 `p = gcd(c, N)` 就完成了分解。

有了 p、q 就能求 `d = 3^{-1} mod phi`，解出 key，取前 16 字节做 AES 密钥。

## 解题脚本

```python
from Crypto.Util.number import long_to_bytes
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import math

N = 18795243691459931102679430418438577487182868999316355192329142792373332586982081116157618183340526639820832594356060100434223256500692328397325525717520080923556460823312550686675855168462443732972471029248411895298194999914208659844399140111591879226279321744653193556611846787451047972910648795242491084639500678558330667893360111323258122486680221135246164012614985963764584815966847653119900209852482555918436454431153882157632072409074334094233788430465032930223125694295658614266389920401471772802803071627375280742728932143483927710162457745102593163282789292008750587642545379046283071314559771249725541879213
c = 10533300439600777643268954021939765793377776034841545127500272060105769355397400380934565940944293911825384343828681859639313880125620499839918040578655561456321389174383085564588456624238888480505180939435564595727140532113029361282409382333574306251485795629774577583957179093609859781367901165327940565735323086825447814974110726030148323680609961403138324646232852291416574755593047121480956947869087939071823527722768175903469966103381291413103667682997447846635505884329254225027757330301667560501132286709888787328511645949099996122044170859558132933579900575094757359623257652088436229324185557055090878651740
iv = b'\x91\x16\x04\xb9\xf0RJ\xdd\xf7}\x8cW\xe7n\x81\x8d'
ciphertext = bytes.fromhex("bf87027bc63e69d3096365703a6d47b559e0364b1605092b6473ecde6babeff2")

p = math.gcd(N, c)
q = N // p
assert p * q == N

d = pow(3, -1, (p - 1) * (q - 1))
key_int = pow(c, d, N)
key_bytes = long_to_bytes(key_int)[:16]

pt = AES.new(key=key_bytes, iv=iv, mode=AES.MODE_CBC).decrypt(ciphertext)
print(unpad(pt, 16))
```

## flag
```
flag{m_m4y_6e_divIS1b1e_by_p?!}
```

## 备注
- jiegec（Redbud）、Ginkgo、DexterJie、Lst4r、W&M 五份 WP 的结论完全一致；本题极可能是本场「最简单的 Crypto」，但需要跳过低加密指数的思维定式。
- 密文解出后带一个 `\x01` 填充字节，`unpad` 后即为纯 flag。
