# 出口管制（第6题 Crypto）

FIRMWARE_NOTES.txt 是一份 1996 年的 HSM 现场维护记录，里面埋了三个设定。第一段说 nonce 等于消息哈希的前若干字节拼上随机部分，随机部分的熵最多九十六位。第二段说密钥仪式里 DH 值只保留低八字节。第三段是个 2038 年的归档标记，没有实际内容。

这三段话合起来就是三级退化。nonce 部分泄露，让 ECDSA 的私钥可以通过格攻击恢复。DH 被截断到六十四位，让离散对数只有六十四位。两把钥匙首尾相连，前者开配置容器，后者开金库。

source 目录下的 lib40.py 是泄漏的板级库，里面有完整的曲线、ECDSA 和密钥派生实现。所有编码格式以它为准，这比猜要可靠得多。

第一件事是验签。handshakes.json 里有八条签名和一个公钥，我对每一条算 SHA256(msg) 当摘要去验。八条全过。确认摘要取法是不取模的原始 SHA256。如果验签不过，说明取法错了，可能是对曲线阶取模、可能是拼了别的字段、可能是编码不是 UTF-8，这些都是要用验签来排除的。

八条通过之后上格。题面写的是哈希前若干字节拼随机部分，两个问号看着像只是长度未知。我最初假设随机部分是三十二、六十四或九十六位，且 nonce 总长满三十二字节。按这些假设扫了一遍，全部 miss，一个都没中。

实测 nonce 只有二十二字节，哈希保留十字节、随机十二字节。题面没给，只能靠扫全参数族得到。扫法是按可能的 nonce 总长从十六到三十二逐个试，每个长度下再枚举哈希保留的字节数，覆盖拼不满三十二字节的情况。

格的维度是签名条数加二，也就是十。放大系数取二的随机位数次方。短向量形如各个未知小量乘放大系数、私钥乘系数再乘曲线阶、以及放大系数本身。归约之后从任一行提取私钥，取最后一列非零的那一行，用它倒数第二项除以最后一项再乘曲线阶，需要整除。

提取出来之后过两道校验才敢用。第一道是乘上基点等于公钥。第二道是把私钥代回所有八条签名，反算的每个 nonce 减去已知前缀之后都要小于放大系数。两个条件同时满足才算成功。

私钥拿到之后解配置容器。密钥是 SHA256 拼上前缀和私钥的三十二字节大端编码。magic 长度不等于偏移。文件头看着像十一字节的 EXP40CONF1，但实际 magic 是十字节的 EXP40CONF，后面那个一是版本号。用十一去切会解出乱码，用十才对。稳妥的做法是不猜，从零到二十逐个试偏移，用解出来是不是可读 JSON 来判定。

配置里给出 DH 的三个参数，p 是 1024 位安全素数，g 的阶是 q，h 是 g 的 x 次方，x 是截断到六十四位的 ECDH 值。字段名叫 vault_blob_b64，内容是十六进制不是 base64。直接按 base64 解会报 padding 错误，按十六进制解立刻看到 EXP40VAULT1 头。判断编码不要看字段名，看 magic。

六十四位离散对数这一段是纯算力。理论上二的三十三次方次群运算，实际要做的是选一个算法。

暴力是二的六十四次方，不可能。BSGS 标准参数要二的三十三次方内存，也就是三十多 G，本机八 G 跑不动。Pollard 的 rho 和 lambda 都是常数内存，理论步数差不多，但 lambda 有跳表优化会更稳。

lambda 版本跑了二的三十二次方步未中，分区函数的变量写反了。正确关系是 x 等于 g 的 a 次方乘 h 的 b 次方，所以乘 g 应该让 a 加一、乘 h 应该让 b 加一。我把这两行互换着写了，导致 a 和 b 完全颠倒，永远不会收敛。该 bug 不报错、不崩，只是一直找不到。

修正之后才跑通。同时把 BSGS 改成分片版本，控制单片内存，三十二线程三轮跑下来二十二分钟命中。x 是一七零九五九九三一九七五八三一八一九五一，验证 g 的 x 次方模 p 等于 h。

最后一层，密钥是 SHA256 拼上前缀和 x 的八字节大端编码，解开三十字节密文得到 flag。

三个静默失败：参数扫不全、magic 长度猜错、变量写反，都不会报错，只会给出"没有结果"。每步做独立校验：验签、公钥比对、JSON 可解析、g 的 x 次方等于 h，任何一步不通就停。

```
from fractions import Fraction

def lattice_rows(zrs, nbits_known, nbits_rand, order):
    """按 HNP 构造格的行向量。zrs = [(z,r,s)]"""
    span = 1 << nbits_rand
    kol = []
    for (z, r, s) in zrs:
        inv_s = pow(s, -1, order)
        hi = (z >> (256 - nbits_known)) << nbits_rand
        kol.append((r * inv_s % order, (z * inv_s - hi) % order))
    cnt = len(kol)
    rows = [[Fraction(0)] * (cnt + 2) for _ in range(cnt)]
    for i in range(cnt):
        rows[i][i] = Fraction(order)
    tail_a = [Fraction(v) for v, _ in kol] + [Fraction(span, order), Fraction(0)]
    tail_b = [Fraction(w) for _, w in kol] + [Fraction(0), Fraction(span)]
    rows.append(tail_a)
    rows.append(tail_b)
    return rows, span

def extract_key(red_rows, cnt, order, pub):
    """从归约结果里找私钥"""
    for vec in red_rows:
        if vec[-1] == 0:
            continue
        ratio = vec[cnt] / vec[-1] * Fraction(order, 1)
        if ratio.denominator != 1:
            continue
        k = int(ratio) % order
        if point_mul(k, G) == pub:
            return k
    return None

def sweep_params(zrs, order, pub):
    """扫 nonce 长度 + 哈希保留字节"""
    for total in range(16, 33):
        for keep in range(1, total):
            rows, span = lattice_rows(zrs, keep * 8, (total - keep) * 8, order)
            k = extract_key(reduce_lll(rows), len(zrs), order, pub)
            if k is not None:
                return k, total, keep
    return None, 0, 0

dpk, tlen, klen = sweep_params(sig_list, N, Q)
assert all(check_nonce(dpk, tlen, klen, e) for e in sig_list)
```

flag 值：flag{6efb186b1aa55f1dc0a5e13c}
