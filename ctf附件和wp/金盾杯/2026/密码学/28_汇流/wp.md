# 汇流（第28题 Crypto）

附件只有一个压缩包。用解压软件打开会发现里面只有一个加密的文本文件，但题目说的又是另外两个文件，说明真正的数据不在常规位置。

看文件末尾的十六进制，能看到三个 ASCII 字节九八七夹在两个 ZIP 之间。第一个 ZIP 到偏移三十一万六千五百零一，然后三个字节，然后第二个 ZIP 到三十一万六千七百零四。

为什么解压软件只看到第二个，因为 ZIP 是从文件末尾读中央目录结束记录来定位的，拼接包里最后一个结束记录属于第二份，所以只认第二份。

要找全就得从前往后扫结束记录的位置，再确认第二个本地文件头的起始。第一份解出来才是题目真正给的那两个文件。

第二层是解封装。看 verifier.py 里的逻辑，跳过 FLW 加一那个四字节头，用 SHAKE256 对一个固定字符串生成等长掩码，异或之后还要 zlib 解压。解出来是指令序列加一个输出槽号。

脚本里定义了多个全零判定，只有文件头指定的那个槽是最终判定。本题是一零五六。

第三层展开成方程组。把十九个输入字节记作变量，在模二百五十七的域上运算。指令里的仿射操作是某个槽等于若干槽的线性组合加常数。展开的时候把早期乘积写成输入变量的单项式，把后期乘积槽和中间判定槽暂当独立符号。

合并同类项会发现一件好事：后期乘积和中间判定的系数全部为零，说明它们在最终表达式里被消掉了。剩下的是十九条三元方程，变量是十九个。

直接丢给 SMT 求解器会挂，因为方程稠密。

第四层：看三次齐次部分有没有结构。把每条方程的三次部分写成对称三阶张量，具体的做法是把某个二次乘一次的系数均分给三种下标排列，除法在模二百五十七下做。

沿一个下标把张量切成矩阵。如果三次部分是由同一组线性形式的立方混合而成，这些切片就能写成同一个矩阵转置、对角矩阵、同一个矩阵的乘积形式。取一个可逆切片归一化之后，这些矩阵可交换，于是能同时对角化。

具体做法是取归一化矩阵的随机线性组合，直到特征值全部互异，用对应的特征向量构造变换矩阵。代进去之后逐项检查三次交叉项，本题实测全部消失。

三次交叉项消失之后再处理二次和一次。把十九条方程关于立方的系数矩阵化成单位矩阵之后，二次交叉项和一次交叉项也全没了，每条方程只剩一个变量。

剩下的就是一维三次方程，直接枚举零到二百五十六找根。十九条各恰好一个根，拼起来就是输入向量，凑齐之后再乘回变换矩阵。

三个输出槽都能解出一串像 flag 的东西：三九八槽解出 AI_says_true、一六六零槽解出 Trust_No_Byte、一零五六槽解出 No_AI_No_flag。前两个跑 verifier 都是拒绝，只有第三个通过。

三个字符串是陷阱，判据是跑校验器。

拿到通过的那个之后，取花括号里的内容，拼上两份压缩包之间的九八七，才是真正的口令。

第六层是自密钥流。解开第二个压缩包里的加密文件，得到一串看着像 UUID 的密文。已知明文以 flag 开头，算前四个字母的位移是十八、十七、十六、五。前三个正好等于九八七三个字符减去大写 A 再对二十六取模，第四个对应已经解出来的 F。

这就说明密钥流是自扩展的，每解出一个字符就把它的大写追加到密钥流末尾。

两个不对称点：只有小写字母消耗密钥位，数字和连字符原样通过但仍然要追加；追加的是明文的大写，不是密文。因此必须顺序解密。

```
import re, zlib, io, zipfile, random
from Crypto.Hash import SHAKE256

RAW = open("汇流.zip", "rb").read()

def cut_zip(raw):
    marks = [m.start() for m in re.finditer(b"PK\x05\x06", raw)]
    first, last = 0, len(raw)
    seg = raw[316501:316504]
    return raw[:316501], raw[316504:], seg

z1, z2, glue = cut_zip(RAW)
zh = zipfile.ZipFile(io.BytesIO(z1))
rawrelay = zh.read("relay.dat")

def unmask(blob):
    inner = blob[4:]
    ks = SHAKE256.new(b"confluence/tape/1").read(len(inner))
    return zlib.decompress(bytes(p ^ q for p, q in zip(inner, ks)))

prog = unmask(rawrelay)

def triad_tensor(coefs, n, prime):
    """构造对称三阶张量的切片列表"""
    tens = [[[0]*n for _ in range(n)] for _ in range(n)]
    for (i, j, k), c in coefs.items():
        half = c * pow(3, -1, prime) % prime
        for perm in {(i,j,k), (i,k,j), (j,i,k),
                     (j,k,i), (k,i,j), (k,j,i)}:
            tens[perm[0]][perm[1]][perm[2]] = \
                (tens[perm[0]][perm[1]][perm[2]] + half) % prime
    return tens

def simultaneous_diag(slices, prime):
    """同时对角化，返回基变换矩阵"""
    B0 = slices[0]
    Binv = mat_inv(B0, prime)
    norm = [mat_mul(Binv, M, prime) for M in slices]
    for _ in range(200):
        w = [random.randrange(1, prime) for _ in norm]
        comb = mat_add_many(norm, w, prime)
        ev = eigen_vectors(comb, prime)
        if len(ev) == len(slices):
            return ev
    raise RuntimeError("对角化失败")

def cubic_roots(a, b, c, prime=257):
    hits = []
    for v in range(prime):
        if (v*v*v + a*v*v + b*v + c) % prime == 0:
            hits.append(v)
    return hits

T = triad_tensor(cubic_part, 19, 257)
V = simultaneous_diag(T, 257)
roots = [cubic_roots(*monic_coefs[i], 257)[0] for i in range(19)]

def selfkey_dec(ct, seed):
    ks = list(seed)
    res = []
    pos = 0
    for ch in ct:
        if ch.isalpha():
            sh = (ord(ks[pos].upper()) - 65) % 26
            ch = chr(97 + (ord(ch) - 97 - sh) % 26)
            pos += 1
        res.append(ch)
        ks.append(ch.upper())
    return "".join(res)

print(selfkey_dec("xcql{34ne4g54-63i3-4266-n6s9-235hh388q18d}", "987"))
```

flag 值：flag{34ce4a54-63c3-4266-b6f9-235fd388d18d}
