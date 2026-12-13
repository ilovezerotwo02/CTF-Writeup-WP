# 信任链崩塌（第13题 Misc）

附件是三个文件，firmware_note.txt 是现场维护笔记，case.json 放曲线参数和公钥，capture.jsonl 每行一条签名记录。笔记里关于 nonce 生成方式的那几句是整道题的钥匙，它决定了后面能不能用格攻击。

先验签。capture.jsonl 一共六十四条记录，我对每一条算 SHA256(msg) 当摘要，然后用 case.json 里的公钥去验证。结果只有四十八条通过。剩下十六条是诱饵，摘要取法都没问题，但签名本身和公钥对不上。

不是为了"确认了哈希取法"，而在于筛掉污染数据。如果六十四条直接丢进格里，短向量根本不存在，你只会得到一个跑不通的结果，而且不知道是哪里错了。

筛完之后剩下的四十八条正好够用。把它们写成 ECDSA 的标准形式，s 乘 k 恒等于 z 加 r 乘 d 模 n。笔记里说 nonce 的前半段是已知的，形式是 k 等于 u 乘 B 加 v，其中 u 由消息算出来、B 是二的某个幂、v 是未知的小量。代进去整理，v 同余于 d 乘 t 加 c，其中 t 是 r 乘 s 的逆，c 是 z 乘 s 的逆减去 u 乘 B。

这是一个标准的 Hidden Number Problem，用格来解。格的维度是签名条数加二，一共五十。前四十八行对角线放 n 乘一个放大系数，第四十九行放各个 t 乘放大系数再加一个一，最后一行放负的 c 乘放大系数和一个 B 乘放大系数。短向量形如各 v 乘放大系数、d 和 B 乘放大系数。

这里有个细节。c 里的 u 乘 B 那一项可以直接减掉，但更划算的做法是把它居中。也就是说算完 c 之后如果它大于 n 的一半，就减一个 n 变成负数。这样 v 的实际取值范围从零到二的二百四十四次方，变成负的二的二百四十三次方到正的二的二百四十三次方，绝对值小了一半，在格局里等价于省掉一个 bit。对五十维的 LLL 来说，这一个 bit 往往是命中与否的差别。

LLL 我用的是 sympy 的整数实现，没有用 fpylll 的浮点版本。原因是维度五十、数值两百五十六 bit 的规模下，浮点 Gram-Schmidt 会累积误差，最后给出的所谓短向量已经不是格的向量了。sympy 的 lll 是纯整数运算，慢一些但结果可靠，实测直接命中，不需要 BKZ。

恢复出来的私钥要过两道校验才敢信。第一道是乘上基点应该等于公钥。第二道是把这个 d 代回所有四十八条签名，反算出的每个 nonce 减去已知前缀之后都必须小于 B。两个条件同时满足才算成功。

flag 的内容本身也在提示这条路。h1dd3n_numb3r_pr0bl3m 就是 HNP 的全称，题名"信任链崩塌"指的正是 nonce 部分泄露导致私钥暴露这件事。

```python
import json, hashlib

p  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
n  = int(case["n"], 16)
G  = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
      0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def ecdsa_verify(z, r, s, Q):
    w = pow(s, -1, n)
    u1, u2 = z * w % n, r * w % n
    return ec_add(ec_mul(u1, G), ec_mul(u2, Q))[0] % n == r

rows = [json.loads(l) for l in open("capture.jsonl") if l.strip()]
good = [e for e in rows
        if ecdsa_verify(int.from_bytes(hashlib.sha256(e["msg"].encode()).digest(), "big"),
                        e["r"], e["s"], Q)]
print(f"有效 {len(good)}/{len(rows)}")

B = 1 << 244
SCALE = 1 << 64
ts, cs = [], []
for e in good:
    z = int.from_bytes(hashlib.sha256(e["msg"].encode()).digest(), "big")
    si = pow(e["s"], -1, n)
    u = (z >> (256 - 20))
    ts.append(e["r"] * si % n)
    c = (z * si - u * B) % n
    if c > n // 2:
        c -= n
    cs.append(c)

m = len(good)
M = []
for i in range(m):
    row = [0] * (m + 2)
    row[i] = n * SCALE
    M.append(row)
M.append([t * SCALE for t in ts] + [1, 0])
M.append([-c * SCALE for c in cs] + [0, B * SCALE])

from sympy import Matrix
red = Matrix(M).lll()
for row in red.tolist():
    if row[-1] == 0:
        continue
    d = row[m] * n // row[-1]
    if ec_mul(d, G) == Q:
        print(hex(d))
        break
```

flag 值：flag{h1dd3n_numb3r_pr0bl3m_b34ts_th3_cl0ck}
