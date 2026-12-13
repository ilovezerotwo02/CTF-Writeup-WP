---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: homomor_game
方向: Crypto
来源: https://github.com/CTF-Archives/2024-qwbs8
抓取时间: 2026-12-13
完整度: 摘要
---

# homomor_game（Crypto · 强网杯 2024 初赛）

## 题面

> It seems that you enjoy this homomorphic game...Don't you?

## 分析

题目是 **BFV 同态加密**（Microsoft SEAL / TenSEAL 的 sealapi）上的一个「同态计算」游戏。附件给了 `main.py`、`parms`（加密参数）、`public_key`。

题目逻辑（源码见下）：

- `poly_modulus_degree = 8192`、`plain_modulus = 163841`、`g = 5`，安全级 TC128；
- 服务端随机取 `a, b ∈ [1, 8191]`，把多项式 `1x^a`、`1x^b` 分别加密成 `ciphertext_a`、`ciphertext_b`（**只给密文，不给 a、b**）；
- 菜单：`0` 拿两份密文；`1` 生成一次 Galois key（`elt` 自选，只能用一次）；`2` 提交一个「同态计算结果」密文和位置 `pos`，服务端解密后检查 `plaintext[pos] == f(a,b,pos)`；
- `f(a,b) = g^(a-b) + g^(b-a) + g^(3a-b) + g^(a-3b) (mod plain_modulus)`；
- 通过检查即打印 flag。

攻击面：只给一次 Galois key，但 `elt` 由我们指定 ⇒ 可以申请**任意旋转步数**的 key。有了旋转就能把 `x^a` 的密文旋转成常数项，再做同态乘/加，用「明密文同态运算」的方式把上式需要的 `g^(a-b)` 之类指数项做出来。核心是把 `a`、`b` 从密文里「搬到」指数位置：先旋转使 `a` 或 `b` 落到 `pos` 上，再用 `x ↦ g^x` 的乘方同态（BFV 支持密文 × 明文的标量乘与密文乘）。

> 说明：本题的公开题解未检索到（各站 writeup 均未覆盖此题）。上面给出的只是基于官方源码的攻击面分析，具体同态构造与 exp 需自行完成。

## 题目源码（main.py）


```python
import tenseal.sealapi as sealapi
from random import randint
from signal import alarm
import base64

g = 5
poly_modulus_degree = 8192
plain_modulus = 163841

def gen_polynomial(a):
	return '1x^' + str(a)

def f(a, b):
    return (pow(g, a-b, plain_modulus) + pow(g, b-a, plain_modulus) + pow(g, 3*a-b, plain_modulus) + pow(g, a-3*b, plain_modulus))%plain_modulus

def check_result(ctx, decryptor, a, b, pos):
	plaintext = sealapi.Plaintext()
	ciphertext = sealapi.Ciphertext(ctx)
	ciphertext.load(ctx, "app/computation")
	decryptor.decrypt(ciphertext, plaintext)
	assert plaintext[pos] == f(a, b)

def main():
	ctx, public_key, secret_key = load()
	encryptor = sealapi.Encryptor(ctx, public_key)
	a, b = [randint(1, poly_modulus_degree - 1) for _ in range(2)]
	poly_a, poly_b = gen_polynomial(a), gen_polynomial(b)
	plaintext_a, plaintext_b = sealapi.Plaintext(poly_a), sealapi.Plaintext(poly_b)
	encryptor.encrypt(plaintext_a, ciphertext_a)
	encryptor.encrypt(plaintext_b, ciphertext_b)
	galois_used = 0
	while True:
		choice = int(input("Give Me Your Choice:"))
		if choice == 0:      # 拿 ciphertext_a / ciphertext_b
			...
		elif choice == 1:    # 生成一次 galois key，elt 自选
			elt = int(input("Please give me your choice:"))
			galois_key = gen_galois_keys(ctx, secret_key, [elt])
			galois_used = 1
		elif choice == 2:    # 提交 pos 与同态计算密文
			pos = int(input("Give Me Your Position:"))
			recv("app/computation")
			check_result(ctx, decryptor, a, b, pos)
			print(open("app/flag", "rb").read())
```


## flag

公开题解未检索到，flag 未知。
