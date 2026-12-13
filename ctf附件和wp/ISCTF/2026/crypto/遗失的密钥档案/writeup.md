# ISCTF 2026 — Crypto「遗失的密钥档案」Writeup

## Flag

```
ISCTF{h1gh_b1ts_l34k_r3c0v3r_RSA}
```

## 附件 `challenge.json`

- `n`：766 bit，`e = 65537`，`c`
- `p_high`：p 右移 27 位后的值
- `unknown_low_bits = 27`，`p = (p_high << 27) + low`，`0 <= low < 2^27`

## 分析

p 约 384 bit，只丢了低 27 位。正规做法是 Coppersmith（已知高位分解，未知部分远小于 `n^{1/4}`），但 27 bit 只有 2^27 ≈ 1.34 亿种可能，而且 p 是奇数，实际只有 6700 万个候选，**直接爆破** `n % p == 0` 更省事。

8 进程并行，约 4 秒出结果。

## 解题脚本

```python
import json
from multiprocessing import Pool

J  = json.load(open("challenge.json", encoding="utf-8"))
n  = int(J["n"], 16); e = J["e"]; c = int(J["c"], 16)
P0 = int(J["p_high"], 16) << J["unknown_low_bits"]

def work(rng):
    lo, hi = rng
    for x in range(lo | 1, hi, 2):        # p 必为奇数
        if n % (P0 + x) == 0:
            return x

if __name__ == "__main__":
    N = 1 << J["unknown_low_bits"]; step = N // 64
    with Pool(8) as pool:
        for x in pool.imap_unordered(work, [(i, i + step) for i in range(0, N, step)]):
            if x is not None:
                p = P0 + x; q = n // p
                d = pow(e, -1, (p - 1) * (q - 1))
                m = pow(c, d, n)
                print(x, m.to_bytes((m.bit_length() + 7) // 8, "big"))
                pool.terminate(); break
```

输出：

```
105884465 b'ISCTF{h1gh_b1ts_l34k_r3c0v3r_RSA}'
```

## 要点

- 低位缺失位数小（≤ 30 左右）时直接爆破最快；
- 缺得多（例如缺一半以内）就用 Coppersmith：`f(x) = P0 + x`，在模未知因子 p 下求小根，Sage 里 `f.small_roots(X=2^k, beta=0.4)`。
