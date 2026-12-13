# 第一个公钥（第7题 Crypto）

vault.blob 只有四十二字节，头十三字节是 MH1978VAULT1。MH1978 就是 Merkle 和 Hellman 在 1978 年提出的背包公钥密码，这是历史上第一个公钥加密方案。题目把这个标记直接写在文件头里，等于把路线图给了。

pubkey.txt 是十六进制大整数，每行一个，一共二百五十二个，每个六百二十四位。vault.blob 剩下的二十九字节就是密文。

先算背包问题的密度，即物品个数除以最大物品的二进制位长：也就是 252 除以 624，约等于 0.404。

这个数字决定了一切。当密度小于 0.94 的时候，格攻击是可行的；大于 0.94 时子集和问题趋于困难。0.404 远低于阈值，意味着不需要恢复私钥、不需要破解 Merkle-Hellman 的模乘变换，直接解这个子集和就行。

格是这样构造的。要求的是若干个大整数乘以零或一、加起来等于目标值。用 CJLOSS 的形式，维度是物品数加一。前 n 行是单位矩阵的对应位置放一，最后一列放对应的大整数乘以一个放大系数。最后一行前 n 项放二分之一，最后一项放目标值乘以放大系数。

放大系数的作用是把整数关系拉进格的短向量里。它不能太大也不能太小：太小则短向量不唯一，格里有大量伪解；太大则数值爆炸，LLL 的中间结果超出精度。经验上取最大值的位长减二作为二的指数。

二分之一在整数格里没法直接表示，所以整体乘二。前 n 行对角线放二、最后一列放两倍的大整数乘放大系数，最后一行前 n 项放一、最后一项放两倍的目标乘放大系数。这样 LLL 归约之后，短向量的前 n 项会落在正负一之间，正一表示选中、负一表示不选。

LLL 必须用整数实现。fpylll 的浮点版本在这个规模下会崩，Gram-Schmidt 的误差累积到后面，返回的行已经不是格的向量。我用的是自己写的有理数 LLL，纯标准库，八条签名两分钟以内能出结果。

拿到选择向量之后，按位拼成字节就是明文。

两个门槛：算密度判断可行性；LLL 用整数实现。浮点 LLL 在这个规模下不报错，只给出验证不通过的假解。

```
import re
from fractions import Fraction
from lll import lll

PKT = open("attachments/pubkey.txt", "rb").read()
WEIGHTS = [int(t, 16) for t in re.findall(rb"[0-9a-fA-F]+", PKT)]
SEALED = open("attachments/vault.blob", "rb").read()[13:]
GOAL = int.from_bytes(SEALED, "big")

def density(ws):
    return len(ws) / max(ws).bit_length()

def cjloss(ws, goal, mult):
    """构造 CJLOSS 格的整数版本（全部乘以 2 消除 1/2）"""
    n = len(ws)
    grid = []
    for i in range(n):
        r = [0] * (n + 1)
        r[i] = 2
        r[n] = 2 * ws[i] * mult
        grid.append(r)
    grid.append([1] * n + [2 * goal * mult])
    return [[Fraction(v) for v in r] for r in grid]

def pick_bits(red, ws, goal):
    n = len(ws)
    for r in red:
        sel = [1 if v > 0 else 0 for v in r[:n]]
        if sum(a * b for a, b in zip(ws, sel)) == goal:
            return sel
    return None

assert density(WEIGHTS) < 0.94
mult = 1 << (max(WEIGHTS).bit_length() - 2)
basis = cjloss(WEIGHTS, GOAL, mult)
sel = pick_bits(lll(basis), WEIGHTS, GOAL)
bits = "".join(str(v) for v in sel)
print(int(bits, 2).to_bytes(len(bits) // 8, "big"))
```

flag 值：flag{6efb186b1aa55f1dc0a5e13c}
