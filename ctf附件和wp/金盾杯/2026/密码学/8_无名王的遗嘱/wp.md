# 无名王的遗嘱（第8题 Crypto）

题面全是隐喻，但 registry.txt 是正式规章，所有字节编码和核验规则以它为准。按它说的顺序，五道门依次是 mirrors、roads、shadows、docket、evidence，每一层的解密密钥是上一层的精确字节编码。所以链路不能跳步，也不能近似，差一个字节后面全崩。

五层里只有接缝那一层是唯一解，其余四层都能解出多个候选，必须靠交叉约束筛。

第一层换字科。六扇旧门和六扇改名门，要求找置换使得对应的矩阵满足同时共轭关系。矩阵是 GF(65537) 上的八乘八。

置换一共七百二十种。对每一种把所有六个方程摊平成齐次线性方程组，每个方程六十四个未知量，六个方程三百八十四个约束。解零空间维度，实测只有排列一二三零五四这一种给出唯一的一维解，其余七百一十九种要么零维要么维度大于一。

一维意味着矩阵只差一个标量倍数，归一化之后唯一。归一化的做法是让首个非零元素等于一。

编码：矩阵六十四元素，最初按每元素两字节算，哈希对不上。看规章里写"每个系数定长编码"才反应过来是每元素三字节，六十四乘三等于一百九十二字节才对。每层哈希的输入长度用对撞确认。

拿到第一层的哈希之后解封 roads。

第二层断尺科。五条路，每条二十七个点，给的是两两距离带重数，一共三百五十一个数。这是经典的一维点集重构问题。

标准解法是最大剩余距离回溯。当前点集已知两个端点，取剩余距离里最大的那个，它要么对应右端新点、要么对应左端新点，两种都试，各消耗掉新点与已知点的所有距离，递归下去。

归一化：每条路解出的点集，左右翻转是等价的，所以有多个等价布局。规章里给了一个布局哈希字段用来筛，五条路各四种布局，一共一千零二十四组合，逐个算哈希对撞。实际命中是下标一零一零零。

一千零二十四次哈希是毫秒级，不剪枝。

第三层是三场影子听证。GF 里二十四项，每项有三个未知系数。三场听证的阶分别是七十三、七十九、八十三，每场给的读数是各系数的幂次乘以位置编码的幂次之和。

关键数字是每场恰好十五个影位，这个不是随便定的。规章里的递推关系给出三乘二十一减 r 不小于 r，解得 r 不大于十五。也就是说每场只能观测到十五个幂次和，而影位总数是二十四，信息不够。

但三场的系数集合是同一个，只是位置不同。所以可以构造一个定位多项式，它的根是各影位的投影，三场共享这个递推关系，联立之后能定出多项式系数。

拿到系数之后求根，再用范德蒙德方程解出每个影位的三个幂次和。然后用牛顿恒等式把幂次和转成初等对称多项式，这三个系数正好是一个三次方程的系数，解出来得到该影位的一到三个系数值。三场解出的集合完全一致，二十四个一个不少。

还原位置靠中国剩余定理。每场给出位置模自己的阶，三个场次合并之后模是七十三乘七十九乘八十三等于四十七万八千六百六十一。

编码按位置升序排，每项十一字节，二十四项一共二百六十四字节，算出哈希解封 docket。

第四层是曲线窗口。椭圆曲线是 y 平方等于 x 立方加 ax 的形式，常数项为零，p 是一百六十九位。基点阶是一百六十七位，分解之后是若干小素数幂的乘积，最大的素因子约二乘十的十次方。

完全光滑意味着 Pohlig-Hellman 可行，每个小因子用 BSGS，最大因子的平方根只有十四万，表很小。三十二位素数那些因子几乎瞬间出结果。

编码时指数是 167 位，转字节必须写死二十一字节。

第五层最复杂，要依次做四件事。

第一件是选证人。二十四句四词短语，要求首尾反义、中间两个词同口音、中间两个词不互为反义。机器摘要推荐了三句，我按推荐验了一遍全都不满足。正确答案是第二十四句，有名回声重鸣无名，回声和重鸣同属声类、有名和无名反义、中间两个不是反义。这一句没被推荐。判据只能是规章定义。

第二件是修抄本。每份八十八席三册，每册四十齿，每册是三十九次多项式在 GF(65537) 上的取值。关键设定是三十四个错席三册共享，也就是说同一个位置的三个册都错。

共享错误位置带来一个好处，可以用同一个错误定位多项式，次数就是三十四。把它乘上原多项式得到一个新的多项式，次数不超过七十三，而且它在新位置上的取值等于观测值乘以错误多项式在那些位置的取值。未知量是新多项式的七十四系数乘三册加错误多项式的三十四系数，共两百五十六；方程是八十八席乘三册，两百六十四。超定但有唯一解，因为错误位置共享让实际自由度就是两百五十六。

解出来之后做多项式除法，得三个三十九次多项式，一百二十齿，每齿两字节，共二百四十字节，这是王冠高位。

第三件是恢复尾巴。王冠高位是破损签名的高位，缺末尾二十乘七等于一百四十位。选第二十四句的证词摘要当真誓。

构造关于未知尾巴的多项式，它的根在模未知素因子的意义下存在，这就是未知约数 Coppersmith 的场景。参数取 beta 零点五、mm 六、tt 十八，格维三十六，界是二的百四次方。这个参数组合我调了很久，太小则格不够、太大则数值爆炸。复原出一百四十位尾巴之后得到完整签名。

第四件是问最大公约数。签名立方的值与真誓之差，和模数取最大公约数，结果是那个一千零二十四位的素因子。原理是签名立方模 p 等于真誓、但模 q 不等于，也就是一扇门认得真誓、另一扇门被喂了谎言。这是 RSA 中国剩余定理故障攻击的经典形态。

最后开黑信封，密钥是哈希拼上两个素因子的定长编码，加密方式带认证，认证头是固定的标签，通过之后解出 flag。

```
import hashlib, itertools
from fractions import Fraction

def kernel(A, B, prime=65537):
    """求满足 A_i S = S B_j[i] 的一维解空间"""
    rows = []
    for i in range(6):
        for rr in range(8):
            for cc in range(8):
                line = [0] * 64
                for kk in range(8):
                    line[kk*8+cc] = (line[kk*8+cc] + A[i][rr][kk]) % prime
                    line[rr*8+kk] = (line[rr*8+kk] - B[i][kk][cc]) % prime
                rows.append(line)
    return rows

def rref(lines, prime):
    """行化简，返回 (秩, 主元位置)"""
    m = [r[:] for r in lines]
    rank = 0
    piv = []
    for col in range(len(m[0])):
        sel = -1
        for r in range(rank, len(m)):
            if m[r][col] % prime:
                sel = r
                break
        if sel < 0:
            continue
        m[rank], m[sel] = m[sel], m[rank]
        inv = pow(m[rank][col], -1, prime)
        m[rank] = [(v * inv) % prime for v in m[rank]]
        for r in range(len(m)):
            if r != rank and m[r][col] % prime:
                f = m[r][col]
                m[r] = [(a - f * b) % prime for a, b in zip(m[r], m[rank])]
        piv.append(col)
        rank += 1
    return rank, piv, m

def find_perm(A, B, prime=65537):
    for cand in itertools.permutations(range(6)):
        Bl = [B[cand[i]] for i in range(6)]
        rank, piv, red = rref(kernel(A, Bl, prime), prime)
        if len(piv) == 63 and rank == 63:
            free = [c for c in range(64) if c not in piv]
            if len(free) == 1:
                vec = [0] * 64
                vec[free[0]] = 1
                for r, pc in enumerate(piv):
                    vec[pc] = (-red[r][free[0]]) % prime
                return cand, vec
    return None, None

def turnpike_resolve(dists, span, acc, cur):
    if not dists:
        acc.append(sorted(cur))
        return
    big = max(dists)
    for v in {big, span - big}:
        if v in cur or v < 0 or v > span:
            continue
        need = [abs(v - q) for q in cur]
        if any(need.count(d) > dists.count(d) for d in set(need)):
            continue
        left = dists[:]
        ok = True
        for d in need:
            if d in left:
                left.remove(d)
            else:
                ok = False
                break
        if ok:
            turnpike_resolve(left, span, acc, cur + [v])

def newton_to_roots(p1, p2, p3, prime):
    """从幂和还原三个根"""
    e1 = p1 % prime
    e2 = (p1*p1 - p2) * pow(2, -1, prime) % prime
    e3 = (p1*p1*p1 - 3*p1*p2 + 2*p3) * pow(6, -1, prime) % prime
    found = []
    for t in range(prime):
        if (t*t*t - e1*t*t + e2*t - e3) % prime == 0:
            found.append(t)
    return found

def ph_solve(g, h, prime, order, factors):
    """Pohlig-Hellman"""
    res, mods = [], []
    for q, e in factors:
        sub = order // q
        gi = pow(g, sub, prime)
        hi = pow(h, sub, prime)
        lo, hi_b = 0, q
        while lo < hi_b:
            mid = (lo + hi_b) // 2
            if pow(gi, mid, prime) == hi:
                lo = mid
                break
            hi_b = mid
        res.append(lo)
        mods.append(q ** e)
    return crt_combine(mods, res)

perm, Svec = find_perm(MIRROR_A, MIRROR_B)
blob = b"".join(int(v).to_bytes(3, "big") for v in Svec)
H = hashlib.sha256(b"CY300/RECKONING/MIRROR/v1\x00" + blob).digest()
```

flag 值：flag{three_witnesses_68b4abdff9bb21c0dfb4036d}
