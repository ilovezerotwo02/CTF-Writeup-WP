---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: RSA_NestingDoll
方向: 密码学
来源: moyuin.top https://moyuin.top/blog/；sunnyhmz.top（VMw@r3） https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup；蚁景网安实验室 https://www.yijinglab.com/specialized/20260116083502
抓取时间: 2026-12-13
完整度: 完整
---

# RSA_NestingDoll 密码学 Writeup

## 题面

> 无描述

## 公开题解

### 来源：moyuin.top

> 原文：https://moyuin.top/blog/

### RSA\_NestingDoll

源码做了两层 RSA：

- **内层模数**：(n1=p1q1r1s1n\_1=p\_1q\_1r\_1s\_1n1​=p1​q1​r1​s1​)，四个 512-bit 素数相乘。
- **外层模数**：(n=pqrsn=pqrsn=pqrs)，其中每个外层素数由函数 `get_smooth_prime` 生成。
- 公钥指数：(e=65537e=65537e=65537)
- 密文：(c=me mod n1c = m^e \bmod n\_1c=memodn1​)

解题逻辑可以是：

1. 从 `output.txt` 读出 n1,n,cn\_1,n,cn1​,n,c
2. 计算 L=lcm(1..220)L=\mathrm{lcm}(1..2^{20})L=lcm(1..220)，令 M=n1⋅LM=n\_1\cdot LM=n1​⋅L
3. 用“已知 (λ(n)\lambda(n)λ(n)) 倍数分解”算法递归分解外层 nnn 得到 p,q,r,sp,q,r,sp,q,r,s
4. 计算 p1=gcd⁡(p−1,n1)p\_1=\gcd(p-1,n\_1)p1​=gcd(p−1,n1​) 等，拿到内层四个素数并验证乘积为 n1n\_1n1​
5. 计算 φ(n1)=∏(pi−1)\varphi(n\_1)=\prod(p\_i-1)φ(n1​)=∏(pi​−1)，再求 d=e−1 mod φ(n1)d=e^{-1}\bmod\varphi(n\_1)d=e−1modφ(n1​)
6. 解密 m=cd mod n1m=c^d\bmod n\_1m=cdmodn1​，转为 256 字节，提取 `flag{...}`
   从而编写脚本代码：

```
#!/usr/bin/env python3
import math
import os
import random
import re
from dataclasses import dataclass


def parse_output(path: str):
    n1 = n = c = None
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("[+] inner RSA modulus"):
                n1 = int(line.split("=")[-1].strip())
            elif line.startswith("[+] outer RSA modulus"):
                n = int(line.split("=")[-1].strip())
            elif line.startswith("[+] Ciphertext"):
                c = int(line.split("=")[-1].strip())
    if not (n1 and n and c):
        raise ValueError("Failed to parse output.txt")
    return n1, n, c


def primes_up_to(n: int):
    """Simple sieve, returns list of primes <= n."""
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[:2] = b"\x00\x00"
    limit = int(n ** 0.5)
    for p in range(2, limit + 1):
        if sieve[p]:
            step = p
            start = p * p
            sieve[start : n + 1 : step] = b"\x00" * (((n - start) // step) + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


def lcm_1_to_B(B: int) -> int:
    """Compute L = lcm(1..B) via prime powers."""
    L = 1
    for p in primes_up_to(B):
        pk = p
        while pk * p <= B:
            pk *= p
        L *= pk
    return L


def is_probable_prime(n: int) -> bool:
    if n < 2:
        return False
    small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for p in small_primes:
        if n % p == 0:
            return n == p
    # Miller-Rabin deterministic bases for 64-bit don't apply; but our factors are huge.
    # Use a few random bases; we mainly need to stop recursion when factor is prime.
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2

    def check(a: int) -> bool:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            return True
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                return True
        return False

    for a in [2, 325, 9375, 28178, 450775, 9780504, 1795265022]:
        if a % n == 0:
            continue
        if not check(a):
            return False
    return True


def find_factor_with_lambda_multiple(N: int, m: int, max_tries: int = 128) -> int | None:
    """Factor N given a multiple m of lambda(N). Returns a nontrivial factor or None."""
    # m = 2^s * t
    t = m
    s = 0
    while t % 2 == 0:
        t //= 2
        s += 1

    for _ in range(max_tries):
        a = random.randrange(2, N - 1)
        if math.gcd(a, N) != 1:
            g = math.gcd(a, N)
            if 1 < g < N:
                return g
            continue

        x = pow(a, t, N)
        if x == 1 or x == N - 1:
            continue

        for _ in range(s):
            y = (x * x) % N
            if y == 1:
                g = math.gcd(x - 1, N)
                if 1 < g < N:
                    return g
                break
            if y == N - 1:
                break
            x = y
    return None


def factor_with_lambda_multiple(N: int, m: int) -> list[int]:
    """Recursively factor N given multiple of lambda(N)."""
    if N == 1:
        return []
    if is_probable_prime(N):
        return [N]

    f = find_factor_with_lambda_multiple(N, m)
    if f is None:
        raise RuntimeError("Failed to factor N with given lambda multiple; try increasing tries")
    return factor_with_lambda_multiple(f, m) + factor_with_lambda_multiple(N // f, m)


def invmod(a: int, mod: int) -> int:
    # Python 3.8+: pow(a, -1, mod)
    return pow(a, -1, mod)


def long_to_bytes(n: int, length: int | None = None) -> bytes:
    if n == 0:
        out = b"\x00"
    else:
        out = n.to_bytes((n.bit_length() + 7) // 8, "big")
    if length is not None:
        out = out.rjust(length, b"\x00")
    return out


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    n1, n, c = parse_output(os.path.join(here, "output.txt"))

    B = 2**20
    print("[+] building L = lcm(1..2^20) (this may take ~10-60s)...")
    L = lcm_1_to_B(B)
    m = n1 * L
    print(f"[+] m bits = {m.bit_length()}")

    print("[+] factoring outer modulus n using known lambda multiple...")
    outer_factors = factor_with_lambda_multiple(n, m)
    outer_factors.sort()
    print(f"[+] outer factors ({len(outer_factors)}):")
    for f in outer_factors:
        print(f"    {f}")

    # Extract inner primes via gcd(p-1, n1)
    inner = []
    rem = n1
    for p in outer_factors:
        g = math.gcd(p - 1, rem)
        if g != 1 and g != rem:
            inner.append(g)
            rem //= g
    if rem != 1:
        inner.append(rem)

    inner = list(dict.fromkeys(inner))
    if len(inner) != 4:
        # Try gcd against full n1 (in case rem logic missed)
        inner = []
        tmp = n1
        for p in outer_factors:
            g = math.gcd(p - 1, n1)
            if g != 1:
                inner.append(g)
        # Dedup and try to complete by dividing
        inner = sorted(set(inner))
        rem = n1
        fixed = []
        for g in inner:
            if rem % g == 0:
                fixed.append(g)
                rem //= g
        while rem != 1 and not is_probable_prime(rem):
            # shouldn't happen; inner primes are prime
            break
        if rem != 1:
            fixed.append(rem)
        inner = fixed

    inner.sort()
    print(f"[+] inner prime factors ({len(inner)}):")
    for f in inner:
        print(f"    {f}")

    if math.prod(inner) != n1:
        raise RuntimeError("Inner factors do not multiply back to n1")

    e = 65537
    phi = 1
    for p in inner:
        phi *= (p - 1)
    d = invmod(e, phi)
    m_plain = pow(c, d, n1)
    pt = long_to_bytes(m_plain, 256)

    # Extract flag-like substring
    m1 = re.search(rb"flag\{[^\}]{1,200}\}", pt)
    if m1:
        print("[+] flag:", m1.group(0).decode("utf-8", errors="replace"))
        return

    m2 = re.search(rb"[A-Za-z0-9_\-]{0,10}\{[^\}]{1,200}\}", pt)
    if m2:
        print("[+] possible flag:", m2.group(0).decode("utf-8", errors="replace"))
    else:
        print("[!] could not locate flag pattern; plaintext (hex) starts with:")
        print(pt[:64].hex())


if __name__ == "__main__":
    main()


```

### 来源：sunnyhmz.top（VMw@r3）

> 原文：https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup

## RSA\_NestingDoll

```python
import gmpy2
import sys
from Crypto.Util.number import long_to_bytes

# 设置递归深度，防止递归分解时报错
sys.setrecursionlimit(2000)

# ================= 题目数据 =================
n1 = 16141229822582999941795528434053604024130834376743380417543848154510567941426284503974843508505293632858944676904777719167211264225017879544879766461905421764911145115313698529148118556481569662427943129906246669392285465962009760415398277861235401144473728421924300182818519451863668543279964773812681294700932779276119980976088388578080667457572761731749115242478798767995746571783659904107470270861418250270529189065684265364754871076595202944616294213418165898411332609375456093386942710433731450591144173543437880652898520275020008888364820928962186107055633582315448537508963579549702813766809204496344017389879
n = 484831124108275939341366810506193994531550055695853253298115538101629337644848848341479419438032232339003236906071864005366050185096955712484824249228197577223248353640366078747360090084446361275032026781246854700074896711976487694783856878403247312312487197243272330518861346981470353394149785086635163868023866817552387681890963052199983782800993485245670437818180617561464964987316161927118605512017355921555464359512280368738197370963036482455976503266489446554327046948670215814974461717020804892983665655107351050779151227099827044949961517305345415735355361979690945791766389892262659146088374064423340675969505766640604405056526597458482705651442368165084488267428304515239897907407899916127394598273176618290300112450670040922567688605072749116061905175316975711341960774150260004939250949738836358264952590189482518415728072191137713935386026127881564386427069721229262845412925923228235712893710368875996153516581760868562584742909664286792076869106489090142359608727406720798822550560161176676501888507397207863998129261472631954482761264406483807145805232317147769145985955267206369675711834485845321043623959730914679051434102698588945009836642922614296598336035078421463808774940679339890140690147375340294139027290793
c = 657984921229942454933933403447729006306657607710326864301226455143743298424203173231485254106370042482797921667656700155904329772383820736458855765136793243316671212869426397954684784861721375098512569633961083815312918123032774700110069081262242921985864796328969423527821139281310369981972743866271594590344539579191695406770264993187783060116166611986577690957583312376226071223036478908520539670631359415937784254986105845218988574365136837803183282535335170744088822352494742132919629693849729766426397683869482842748401000853783134170305075124230522253670782186531697976487673160305610021244587265868919495629
e = 65537

# ================= 1. 准备素数表 (关键修正) =================
print("[*] Generating prime sieve...")
# 题目中 factor = getPrime(20)，最大可能到 2^20 (约104万)
# 必须覆盖这个范围，否则找不到因子！
limit = 1050000
primes = []
is_prime = [True] * (limit + 1)
for i in range(2, limit + 1):
    if is_prime[i]:
        primes.append(i)
        for j in range(i * i, limit + 1, i):
            is_prime[j] = False
print(f"[*] Found {len(primes)} primes up to {limit}.")

# ================= 2. 稳健的 Pollard p-1 分解 =================
def find_factor_pollard_p1_robust(N, primes_list):
    """
    尝试从复合数 N 中分离出一个因子。
    使用 n1 作为预乘指数，然后批量乘以小素数。
    如果批量导致 GCD=N，则进行回溯和逐个检查。
    """
    if gmpy2.is_prime(N):
        return N

    print(f"[*] Attempting to factor modulus of size {N.bit_length()} bits...")

    # 核心：利用 p-1 包含 n1 的因子的特性
    # 先计算 base = 2^n1 mod N
    g = gmpy2.powmod(2, n1, N)

    # 如果一开始就是 1，说明 n1 已经足够分解它了（不太可能，但如果是，说明 n1 是 lcm 的倍数）
    d_initial = gmpy2.gcd(g - 1, N)
    if 1 < d_initial < N:
        return d_initial
    if d_initial == N:
        # 极端情况：n1 直接让所有因子都变为 1
        # 这时候需要减小指数，比如不用 n1，从 2 开始慢慢乘
        print("[!] n1 is too strong initially. Restarting with base 2.")
        g = 2

    block_size = 200 # 批量处理大小

    for i in range(0, len(primes_list), block_size):
        chunk = primes_list[i : i + block_size]

        # 计算当前批次的乘积指数
        E_chunk = 1
        for p in chunk:
            E_chunk *= p

        # 尝试应用这个批次
        new_g = gmpy2.powmod(g, E_chunk, N)
        d = gmpy2.gcd(new_g - 1, N)

        if d == 1:
            # 还没找到，继续累积
            g = new_g
            if i % 10000 == 0 and i > 0:
                print(f"    Processed {i} primes...")

        elif 1 < d < N:
            # 成功找到因子！
            print(f"[+] Found factor! {d}")
            return d

        elif d == N:
            # 碰撞！这一批次太猛了，导致 g 变成了 1 (mod 所有因子)
            # 我们需要回退到 g (上一轮的状态)，然后在这个 chunk 里逐个乘
            print(f"[!] Collision detected at chunk {i}. Drilling down single primes...")

            # 使用旧的 g 逐个尝试
            temp_g = g
            for single_p in chunk:
                temp_g = gmpy2.powmod(temp_g, single_p, N)
                d_single = gmpy2.gcd(temp_g - 1, N)
                if 1 < d_single < N:
                    print(f"[+] Found factor during drill-down: {d_single}")
                    return d_single

            # 如果跑完了还是 N (理论上不应该，除非上一步状态已经坏了)，则无法挽救
            print("[-] Drill down failed. This shouldn't happen if math holds.")
            return N

    return N # 没找到

# 主循环分解逻辑
factors_found = []
composites = [n]

while composites:
    curr_n = composites.pop(0)

    # 尝试分解 curr_n
    factor = find_factor_pollard_p1_robust(curr_n, primes)

    if factor == curr_n:
        # 分解失败或它是素数
        if gmpy2.is_prime(curr_n):
            print(f"[+] Identified prime factor: {curr_n}")
            factors_found.append(curr_n)
        else:
            print(f"[-] Failed to decompose composite: {curr_n}")
            # 如果这里失败了，说明素数表还不够大，或者结构特殊
            # 对于这道题，1050000 limit 绝对够了
            break
    else:
        # 成功分解，将两个因子放回队列继续处理
        print(f"[+] Split successful. Adding parts to queue.")
        composites.append(factor)
        composites.append(curr_n // factor)

    # 如果我们已经找到了 4 个因子，检查是否都是素数
    if len(factors_found) + len(composites) == 4 and all(gmpy2.is_prime(x) for x in composites):
        factors_found.extend(composites)
        break

print(f"\n[*] Total prime factors found: {len(factors_found)}")

# ================= 3. 还原内层模数因子并解密 =================
if len(factors_found) == 4:
    print("[*] Recovering inner factors (p1, q1, r1, s1)...")
    factors_n1 = []

    for p_outer in factors_found:
        # p1 = GCD(p - 1, n1)
        p1 = gmpy2.gcd(p_outer - 1, n1)
        if p1 > 1:
            factors_n1.append(p1)
        else:
            print(f"[-] Error recovering p1 from {p_outer}")

    if len(factors_n1) == 4:
        print("[+] All inner factors recovered.")
        # 计算 Phi(n1)
        phi = 1
        for p in factors_n1:
            phi *= (p - 1)


        # 计算私钥 d
        try:
            d = gmpy2.invert(e, phi)
            # 解密
            m = gmpy2.powmod(c, d, n1)
            flag_padded = long_to_bytes(m)

            print("\n" + "="*30)
            print("[+] Decrypted Message:")
            print(flag_padded)
            try:
                print("[+] Flag:", flag_padded.decode())
            except:
                pass
            print("="*30)
        except Exception as err:
            print(f"[-] Error during decryption: {err}")
    else:
        print("[-] Could not recover all 4 inner factors.")
else:
    print("[-] Need exactly 4 factors of n to proceed.")
```

flag{fak3\_r5a\_0f\_euler\_ph1\_of\_RSA\_040a2d35}

### 来源：蚁景网安实验室

> 原文：https://www.yijinglab.com/specialized/20260116083502

## 2.3 RSA\_NestingDoll

本题的get\_smooth\_prime 函数是漏洞存在的地方

在 get\_smooth\_prime(1024, 20, p1) 中，生成素数 p的逻辑本质上是

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/f26152fd-afbd-4949-9d41-2278741199c4.png)

整理一下就会发现p−1=p1×K

其中 K是由一堆 20 位的小素数构成的

- **普通 RSA**：p−1 是随机的，包含大的随机质因子，且这些因子完全不知道
- **本题 RSA**：p−1虽然也包含一个巨大的质因子 p1，但**这个 `p1` 恰好是已知量 `n1` 的一个因子**
- 所以：n1就是打开 p−1的钥匙，因为 n1=p1⋅q1⋅r1⋅s1，所以 **`n1` 必然是 `p1` 的倍数**。既然 p−1包含 p1，那么 p−1

  的绝大部分因子都已经躺在 n1里面了

```
import mathfrom Crypto.Util.number import *from tqdm import tqdm​# --- 题目数据 ---n1 = 16141229822582999941795528434053604024130834376743380417543848154510567941426284503974843508505293632858944676904777719167211264225017879544879766461905421764911145115313698529148118556481569662427943129906246669392285465962009760415398277861235401144473728421924300182818519451863668543279964773812681294700932779276119980976088388578080667457572761731749115242478798767995746571783659904107470270861418250270529189065684265364754871076595202944616294213418165898411332609375456093386942710433731450591144173543437880652898520275020008888364820928962186107055633582315448537508963579549702813766809204496344017389879n = 484831124108275939341366810506193994531550055695853253298115538101629337644848848341479419438032232339003236906071864005366050185096955712484824249228197577223248353640366078747360090084446361275032026781246854700074896711976487694783856878403247312312487197243272330518861346981470353394149785086635163868023866817552387681890963052199983782800993485245670437818180617561464964987316161927118605512017355921555464359512280368738197370963036482455976503266489446554327046948670215814974461717020804892983665655107351050779151227099827044949961517305345415735355361979690945791766389892262659146088374064423340675969505766640604405056526597458482705651442368165084488267428304515239897907407899916127394598273176618290300112450670040922567688605072749116061905175316975711341960774150260004939250949738836358264952590189482518415728072191137713935386026127881564386427069721229262845412925923228235712893710368875996153516581760868562584742909664286792076869106489090142359608727406720798822550560161176676501888507397207863998129261472631954482761264406483807145805232317147769145985955267206369675711834485845321043623959730914679051434102698588945009836642922614296598336035078421463808774940679339890140690147375340294139027290793c = 657984921229942454933933403447729006306657607710326864301226455143743298424203173231485254106370042482797921667656700155904329772383820736458855765136793243316671212869426397954684784861721375098512569633961083815312918123032774700110069081262242921985864796328969423527821139281310369981972743866271594590344539579191695406770264993187783060116166611986577690957583312376226071223036478908520539670631359415937784254986105845218988574365136837803183282535335170744088822352494742132919629693849729766426397683869482842748401000853783134170305075124230522253670782186531697976487673160305610021244587265868919495629e = 65537​# 你之前找到的那个因子，我们可以直接用，减少工作量known_factor = 12094541303222723616975666632268830751848445571951987169074250626437877110205699058506111384472586354084793914769711672322551034923778729430162356351731919​def get_primes(limit):    ps = []    is_p = [True] * (limit + 1)    for p in range(2, limit + 1):        if is_p[p]:            ps.append(p)            for i in range(p * p, limit + 1, p): is_p[i] = False    return ps​print("[*] Generating primes...")primes = get_primes(2**20 + 2000)​n1_factors = {known_factor}curr_n = n# 初始化 A。注意：要在当前的 curr_n 下运算A = pow(3, n1, curr_n)​print("[*] Starting robust factorization...")for p in tqdm(primes):    # 计算 p 的最高幂次    p_pow = p    while p_pow * p <= 2**20:        p_pow *= p        A = pow(A, p_pow, curr_n)        # 检查当前因子    g = math.gcd(A - 1, curr_n)        # 如果找到了因子（哪怕是多个因子的乘积），我们都要处理    if 1 < g < curr_n:        # 这里可能 g 包含了 p, q 等。为了提取 n1 的因子，        # 我们需要尝试把 g 里的每一个素因子抠出来。        # 简单的方法：直接用 g 去试探 n1        f = math.gcd(g - 1, n1)        if f > 1:            # 彻底分解 f            temp_f = f            for k in list(n1_factors):                while temp_f % k == 0: temp_f //= k            if temp_f > 1 and isPrime(temp_f):                n1_factors.add(temp_f)                print(f"\n[+] Found n1 factor: {temp_f}")                # 核心改进：从当前模数中剔除已发现的因子，防止 GCD 变成 n        curr_n //= g        A %= curr_n        elif g == curr_n:        # 这种情况通常由于 base 的选择导致，但在本逻辑中通过 A %= curr_n 极难发生        # 如果发生了，说明当前的 A 已经在所有因子上都等于 1 了        break        if len(n1_factors) >= 4:        break​# 补全逻辑if len(n1_factors) == 3:    p = 1    for x in n1_factors: p *= x    n1_factors.add(n1 // p)​if len(n1_factors) >= 4:    factors = list(n1_factors)    print("\n[!] All factors found. Decrypting...")    phi = 1    for f in factors: phi *= (f - 1)    d = inverse(e, phi)    m = pow(c, d, n1)    flag = long_to_bytes(m)    print("="*30)    # 查找 flag 字符串    if b'flag' in flag:        print(flag[flag.find(b'flag'):].split(b'}')[0].decode() + '}')    else:        print(f"Decrypted (hex): {flag.hex()}")    print("="*30)else:    print(f"\n[-] Still missing factors. Found: {len(n1_factors)}")
```

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/da459429-f982-42bd-ad6e-e2c21766d92f.png)

