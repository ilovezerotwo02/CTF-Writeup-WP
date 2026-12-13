---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: traditional_game
方向: Crypto
来源: https://github.com/CTF-Archives/2024-qwbs8, https://cn-sec.com/archives/3363093.html, https://blog.wm-team.cn/index.php/archives/85, https://blog.s1um4i.com/2024-QWBCTF, https://blog.xmcve.com/2024/11/04/强网杯2024-Writeup, https://dexterjie.github.io/2024/11/04/赛题复现/2024强网杯
抓取时间: 2026-12-13
完整度: 完整
---

# traditional_game（Crypto · 强网杯 2024 初赛）

## 题面

> Since you've made it here, let's now play a Traditional Game from 1997.

## 分析

题目用 `random.seed(secret + str(int(time.time())).encode())` 生成 100 轮比特 `b`，每轮把 `b` 藏进两段 RSA 签名里（`rsa.game(bit 0 payload, bit 1 payload, b)`），需要猜满 100 轮才给私钥相关信息。

关键点：seed 只与 `secret` 和**秒级**时间有关，同时开两个连接有相当大概率撞到同一个 seed。于是可以**双进程交互**：在 A 连接上猜 `1`，根据 A 回显的 correct / wrong 反推出真实比特，再把该比特喂给 B 连接——B 必然全对。这样一次跑满就拿到了 `d_` 与 `blind`（`d_ = private_key_d_upper_part`，`blind` 是掩盖低位用的随机数）。

拿到 `d_`（只有高 659 bit，低位被 blind 掩盖）后需要做 **partial key exposure**。正确解法来自论文 *Small Public Exponent Brings More: Improved Partial Key Exposure Attacks against RSA*：

1. 先算 `k = e*d_h//n + 1`（`d_h = d_ >> 365`），经验证是准确的；
2. 由 `S = N + 1 - e*d_h/k`、`D = sqrt(S² - 4n)` 求出 `p_h = (S+D)/2`，可得到约 105 bit 的 `p` 高位；
3. 再求 `p mod blind`：由 `e*d_l ≡ 1 + k(n+1-p-q) mod blind`，得 `p + q ≡ k^{-1}(1 + k(n+1) - e*d_l) mod blind`，解 `x² - sx + n mod blind` 得 `p mod blind`；
4. 高低位拼接后用 Coppersmith 分解 `n`。


W&M 的另一种写法：把 `d = d' + t*blind`（`t` 取 365 bit）代入后变成**二元 Coppersmith**：`f = e*d_ + e*t*blind - 1 - k + k*y`，其中 `y = p+q`。虽然解不唯一，但可从中取 `p+q` 的高位，再打出 `mod e*blind` 下的低位，最后用 p 高低位分解 `n`。

## 题目源码

```
random.seed(secret + str(int(time.time())).encode())

rsa = RSA()
token = os.urandom(66) 

print( "[+] Welcome to the game!")
print(f"[+] rsa public key: {rsa.get_public_key()}")

coins = 100
price = 100
while coins > 0:
    print("=================================")
    b = random.randint(0,1)
    c = rsa.game(
        b'bit 0:' + os.urandom(114), 
        b'bit 1:' + os.urandom(114), 
        b)
    print("[+] c:",c)
    guessb = int(input("[-] b:"))
    coins -= 1
    if guessb == b:
        price -= 1
        print("[+] correct!") 
    else: 
        print("[+] wrong!") 

if price != 0: 
    print("[-] game over!")
    exit()
```


## 双进程拿 d_ / blind（S1uM4i 版）

```
from pwn import *
from sage.all import *
from Crypto.PublicKey import RSA
from Crypto.Util.number import long_to_bytes
from coppersmith import small_roots
load('tover.sage')

class Gao:
 def __init__(self):
 
        self.conn = remote('39.107.90.219', 26659)
 
 def gao_0(self):
        conn = remote('39.107.90.219', 26659)
        results = []
 for i in range(100):
            conn.sendlineafter('b:', '0')
            result = conn.recvline()
 if b'correct' in result:
                results.append('0')
 else:
                results.append('1')
        conn.close()
 return results

 def gao_1(self, results):
        self.conn.recvuntil('public key: ')
        self.n, self.e = eval(self.conn.recvline())
 for i in range(100):
            self.conn.sendlineafter('b:', results[i])
            result = self.conn.recvline()
 assert b'correct' in result

 def gao_2(self):
        self.conn.recvuntil(b'is: ')
        d_, blind = eval(self.conn.recvuntil(b'.')[:-1])

        self.p, self.q = gao_taowa(d_, blind, self.n, self.e)

 if self.p is not None:
            self.d = inverse_mod(self.e, (self.p - 1) * (self.q - 1))
 return True
 else:
 return False

 def gao_3(self):
        self.conn.recvuntil(b'is: ')
        c = int(self.conn.recvline())
        m = pow(c, self.d, self.n)
        self.conn.sendlineafter('token:', long_to_bytes(m).hex())

 def gao(self):
        results = self.gao_0()
        self.gao_1(results)
 if self.gao_2():
            self.gao_3()
            self.conn.interactive()
 else:
 raise Exception("GG")

if __name__ == '__main__':
    g = Gao()
    g.gao()
```


## 二元 Copper 求解（S1uM4i 版）

```
def gao_taowa(d_, b, n, e):
  ub = 365
  bb = 40
  eb = 128
  pb = 512

 
 
 
  dmb = d_ % 2^ub
  d3b = d_ >> ub
 assert d3b % b == 0
  d3 = d3b // b

 
 
  D = 2^ub * b * d3
  D = e * (D + dmb) - 1
  C1 = 2^(eb + pb - ub)
  C2 = 2^(eb + pb - eb)
  B = matrix(ZZ, [
    [D        , 0 , 0],
    [e * b    , C1, 0],
    [-(n + 1) , 0 , C2]
  ])

  L = B.LLL(3/4)
  k = Integer((L[1] * B^(-1))[-1])

  DD = k * (n+1) - D
  ell = 108
  be = b * e
  ppqhell = (DD // k) >> (pb + 1 - ell)
  ppqlbe = DD * k.inverse_mod(be) % (be)

  error = 4
  pmqhell = floor(pow((ppqhell << (pb + 1 - ell))^2 - 4 * n, 1/2))
  pmqhell >>= pb + 1 - ell + error
  pmqlbe = Zmod(be)(ppqlbe^2 - 4 * n).nth_root(2, all=True)

  phell = ((ppqhell >> error) + pmqhell) // 2

 
 
 
 
 
 for _ in pmqlbe:
    plbe = (ppqlbe + _) * Integer(2).inverse_mod(be) % be

    A = 2^(pb + 1 - ell + error)
    h = phell
    l = plbe
    x2 = Integer((l - A * h) % be)

    PR.<x> = PolynomialRing(Zmod(n))
    f = A * h + x * be + x2
    f = f.monic()
    roots = f.small_roots(X=2^(pb+1-ell+error-eb-bb), beta=0.3, epsilon=0.01)  
 print(roots)

 if roots:        
      k = Integer(roots[0])
      p = A * h + k * be + x2
 if n % p == 0:
        q = n // p
 print('p = %d' % p)
 print('q = %d' % q)
 assert p * q == n
 return p, q
 return None, None
```


## W&M 的完整 exp 链

### 第一步：双进程交互

```
from hashlib import sha256
from pwn import *
context.log_level = 'debug'
import re
import gmpy2
import libnum

a = remote('47.94.237.181',30782)
b = remote('47.94.237.181',30782)

b.recvuntil(b'rsa public key: ')
pubkey = eval(b.recvline())

for i in range(100):
    a.recvuntil(b'[-] b:')
    b.recvuntil(b'[-] b:')
    a.sendline(b'1')
    if b'correct' in a.recvline():
        b.sendline(b'1')
    else:
        b.sendline(b'0')

b.recvuntil(b'is: ')
privkey = eval(b.recvline()[:-2])
b.recvuntil(b'is: ')
enc = eval(b.recvline())

b.recvuntil(b'guess token:')

print('n = ',pubkey[0])
print('e = ',pubkey[1])
print('enc = ',enc)
print('d_ = ',privkey[0])
print('blind = ',privkey[1])

b.sendline(input().encode())
b.recv()
b.recv()
b.recv()
```


### 第二步：一组真实参数（n / e / enc / d_ / blind）

```
n = 72002775317113688540285467671785030264214376134969177894386312150568554267864510238114124791103314081013890542077634384796996108441641259367491852737439283875815904913961193178967651247603461327324881612452957271602668892013627196968069470178106537853725618118244679187226724369629568003877232335388143025421
e = 315877627939914682167275979171048924911

d_ = 51922392037054965957994618792545191283979879052769311017420397943569729387241291615967860347543490837943194867963559620326233806950203605430695561698099370379711352056567716185665995739452373593820321078614603310911807288759647808038104413677259085086482871151447742963730089791217336473149711277887953445987
dh = d_>>365<<365

print(dh*e//n)
print((((d_>>365)+2^40)<<365)*e//n)
k = dh*e//n+1
```


### 第三步：由 d_ 推 k

```
from Crypto.Util.number import *

p = getPrime(512)
q = getPrime(512)
e = getPrime(128)
d = inverse_mod(e,(p-1)*(q-1))
n = p*q
print((e*d-1)/(p-1)/(q-1))

blind_bit = 40
unknown_bit = 365

blind = getPrime(40)
d_ = ((int(d >> unknown_bit) // blind * blind) << unknown_bit) + int(d % blind)
k = (d_>>365<<365)*e//n+1
print(k)

PR.<y> = PolynomialRing(GF(e))
dd= d_+(2^364+t)*blind

f = e * d_-1-k+k*y-k*n
f = f.monic()
ans1 = (f.roots())[0][0]

PR.<y> = PolynomialRing(GF(blind))
dd= d_+(2^364+t)*blind

f = e * d_-1-k+k*y-k*n
f = f.monic()
ans2 = (f.roots())[0][0]

sl = crt([int(ans1),int(ans2)],[e,blind])
```


### 第四步：small_roots 求 p+q 高位

```
from Crypto.Util.number import *

p = getPrime(512)
q = getPrime(512)
e = getPrime(128)
d = inverse_mod(e,(p-1)*(q-1))
n = p*q
print((e*d-1)/(p-1)/(q-1))

blind_bit = 40
unknown_bit = 365

blind = getPrime(40)
d_ = ((int(d >> unknown_bit) // blind * blind) << unknown_bit) + int(d % blind)
k = (d_>>365<<365)*e//n+1
print(k)

PR.<y> = PolynomialRing(GF(e))
dd= d_+(2^364+t)*blind

f = e * d_-1-k+k*y-k*n
f = f.monic()
ans1 = (f.roots())[0][0]
g = y*ans1-y^2-n
ans1 = (g.roots())

PR.<y> = PolynomialRing(GF(blind))
dd= d_+(2^364+t)*blind

f = e * d_-1-k+k*y-k*n
f = f.monic()
ans2 = (f.roots())[0][0]
g = y*ans2-y^2-n
ans2 = (g.roots())

pl = []
for i in ans1:
    for j in ans2:
        pl.append(crt([int(i[0]),int(j[0])],[e,blind]))

PR.<t,y> = PolynomialRing(Zmod(n))
dd= d_+t*blind
f = e * dd-1-k+k*y

res = small_roots(f,[2^365,2^513],m=3,d=3)
sh = (Integer(res[0][1])//(2^240*(e*blind))*(2^240*(e*blind)))

sh,sl = int(sh),int(sl)
R.<x> = PolynomialRing(RR)
f = x*sh-x^2-n
for i in (f.roots()):
    print(int(i[0])//(2^295*(e*blind)))
    print(p//(2^295*(e*blind)))
    print(q//(2^295*(e*blind)))

print(pl)

print(p%(e*blind))
print(q%(e*blind))
```


### 第五步：另一组数据与格构造

```
n =  102642901981254336098741747901172623420780166411939105514052740446882958665848294634734493521923135968206631731063545985873030384483603322024027363922845704172565750971004040435693888211035001187762691190015722006812389086234534328009533471082543961873925283751263529332350672577866481109981599924535404678609
e =  189962433296636397858189439802032661917
enc =  28771293736931749995716546027370674911206676274871427781396414082173158555294868267893888579143759861830466052799720184780861107352149304416397071383905926168134417119958776118941475186883102528786883679401669077012056245905356660833975808039547903562663061693483779468104875191104249885779657493984783162615
d_ =  100565854715514297680956395274954461633846200299142718012397038688128749886083340847497969494321576273757969813340344334088642104646663194967993170982423277963809256758994622541546512573355912794855916475734877810402651996977845354111473025191398757516919400032394220876938377887433988410139688569802853487467
blind =  863346911057
```


### 第六步：small_roots 实现（可直接复用）

```
import itertools
def small_roots(f, bounds, m=1, d=None):
    if not d:
        d = f.degree()

    R = f.base_ring()
    N = R.cardinality() 

    f /= f.coefficients().pop(0) 
    f = f.change_ring(ZZ)

    G = Sequence([], f.parent())

    for i in range(m + 1):
        base = N ^ (m - i) * f ^ i 

        for shifts in itertools.product(range(d), repeat=f.nvariables()):
            g = base * prod(map(power, f.variables(), shifts))
            G.append(g)
    
    B, monomials = G.coefficient_matrix()
    monomials = vector(monomials)

    factors = [monomial(*bounds) for monomial in monomials]
    for i, factor in enumerate(factors):
        B.rescale_col(i, factor)

    B = B.dense_matrix().LLL()

    B = B.change_ring(QQ)
    for i, factor in enumerate(factors):
        B.rescale_col(i, 1 / factor)

    H = Sequence([], f.parent().change_ring(QQ))
    for h in filter(None, B * monomials):
        H.append(h)
        I = H.ideal()
        if I.dimension() == -1:
            H.pop()
        elif I.dimension() == 0:
            roots = []
            for root in I.variety(ring=ZZ):
                root = tuple(R(root[var]) for var in f.variables())
                roots.append(root)
            return roots
    return []

n=72002775317113688540285467671785030264214376134969177894386312150568554267864510238114124791103314081013890542077634384796996108441641259367491852737439283875815904913961193178967651247603461327324881612452957271602668892013627196968069470178106537853725618118244679187226724369629568003877232335388143025421

d_=51922392037054965957994618792545191283979879052769311017420397943569729387241291615967860347543490837943194867963559620326233806950203605430695561698099370379711352056567716185665995739452373593820321078614603310911807288759647808038104413677259085086482871151447742963730089791217336473149711277887953445987
blind=1022253789881
e = 315877627939914682167275979171048924911

k = (d_>>365<<365)*e//n+1
print(k)
d0 = 305686942495898399049381993768424633072311512220602994167415931983633446942350*blind+d_
print((e*d0-1)//k)

PR.<t,y> = PolynomialRing(Zmod(n))
dh = d_>>365
dl = d_%blind
dd= d_+t*blind

f = e * dd-1+k*(y+)-k
for i in range(3,8):
    for j in range(3,8)
    res = small_roots(f,[2^365,2^513],m=j,d=i)
    print(hex(res[0]))
```


### 第七步：p 高低位分解 n

```
from Crypto.Util.number import *

d_ = 35543944120330116255735518733645489603573091842911907294542145633663234716786783315679867957932690565524695409353902407238230794612110053347977693435578424147992257282456254035309964691562747903421859204068006443325340570360806343392553225754316397967193324090858612423946304818214259628194263287347469670466
blind = 757679866771
enc = 19853765442007775876887241200871445335873698995336480258510762108568698654347239404466018587258683380716257697287810506470119048708570691810417483606733656269976330892819998306493425545055270250642091136316635340047265544394031708296941054865358649424861323618308881521370980854619709646182020458999169008788
n = 58273981186201544662497686603513109679871732872710290794332222899533972577334318295883065181401468548089995964427612249110216775058749030840477167325648156157792476414639983292885697153441817705191116555945635579175171648010932408400320937775056359336717949119846917473695481683831886468389055754689273767107
e = 311238058411019550438393569886672869203

blind_bit = 40
unknown_bit = 365

k = (d_>>365<<365)*e//n+1

PR.<y> = PolynomialRing(GF(e))

f = e * d_-1-k+k*y-k*n
f = f.monic()
ans1 = (f.roots())[0][0]
g = y*ans1-y^2-n
ans1 = (g.roots())

PR.<y> = PolynomialRing(GF(blind))

f = e * d_-1-k+k*y-k*n
f = f.monic()
ans2 = (f.roots())[0][0]
g = y*ans2-y^2-n
ans2 = (g.roots())

pl = []
for i in ans1:
    for j in ans2:
        pl.append(crt([int(i[0]),int(j[0])],[e,blind]))

print(pl)
```


```
sh = 43455964700998276860477800987643389941075455294569061
sh = sh*2^170*e*blind

kbit = 242
R.<x> = PolynomialRing(RealField(1000))
f = x*sh-x^2-n

print(f.roots())
for i in (f.roots()):
    ph = (int(i[0])//(2^kbit*(e*blind)))  
    for j in pl:
        R.<x> = PolynomialRing(Zmod(n))
        f = ph*2^kbit*e*blind+x*e*blind+int(j)
        f = f.monic()
        ans = (f.small_roots(X = 2^kbit,beta = 0.4,epsilon = 0.02))
        if ans:
            p =  ph*2^kbit*e*blind+int(ans[0])*e*blind+int(j)
            q = n//p
            phi = (p-1)*(q-1)
            d = inverse_mod(e,phi)
            m = pow(enc,d,n)
            print(hex(m)[2:])
```

## x_dexter_q 的推导笔记

# traditional_game

## step1

同时开两个靶机sh1和sh2，大概率使得seed一样，这样在sh1中一直输入1，如果错误的话，sh2就输入0，反之输入1

## step2

尝试：

d_的生成原理是，先把d的高659位整除blind，最后加上 (d % blind) ，那么我记准确的高659位为$d_h$，实际上我们得到的是$d_h’$，其中 dh' = d_ >> unknown_bit 。并且 $$ d_h = d_h’ + x $$ 这个x的值和blind同数量级

$$ d = ((d_h’+ x)\times 2^{365} + y)\times blind + d_l $$ 取 dh = d_ >> 365

$$ d = d_h\times 2^{365} + d_x\times blind + d_l $$

$$ e[((d_h’ + x)\times 2^{365} + y)\times blind + d_l] = 1 + k[(n+1)-(p+q)] $$

于是有 $$ (ed_h’\times 2^{365}\times blind) + (ex\times2^{365} + y)\times blind + ed_l = 1 + k[(n+1)-(p+q)] $$ k可以用这个式子计算得到，$k = \frac{ed_h\times 2^{365}}{n} + 1$

在模$ed_h\times 2^{365}\times blind$下建立多项式 $$ f = 1 + k[(n+1) - z] - ed_l - (ex\times 2^{365} + y)\times blind \mod (ed_h’\times 2^{365}\times blind) $$ 无果

正解：根据论文： Small Public Exponent Brings More: Improved Partial Key Exposure Attacks against RSA

根据论文一步一步实现攻击即可

第一步是计算$k$，我用$k = \frac{e\times d_h}{n} + 1$计算，经检验是准确的。

第二步拿dh，前面就拿了

第三步是恢复p的高位。根据论文中，先令$S = N + 1 - \frac{(e\times d_h)}{k}$，$D = \sqrt{S^2 - 4n}$，计算$p_h = \frac{S + D}{2}$，这样得到的高位大概有105位正确

第四步是求$p \mod blind$，根据式子$ed_l \equiv 1 + k(n+1 - p- q) \mod blind$，这里可以计算出$p + q \equiv k^{-1}(1 + k(n + 1) - ed_l) \mod blind$，记 s = p+q ，然后解一元二次方程:$x^2 - sx + n \mod blind$，得到$p \mod blind$的值

第五步是求$p \mod e$，和上面的思路一样

第六步分解n

我们现在有 $$ p_1 \equiv p \mod e $$

$$ p_2 \equiv p \mod blind $$

用中国剩余定理求$p_l \equiv p \mod e\times blind$

然后看作$p = t\times (e\times blind) + p_l$，这个t可以用$t_0 = \frac{p_h - p_l)}{e\times blind}$来近似，那么就有$p = (t_0 + x)\times (e\times blind) + p_l$，这个x的差值差不多是240-245bit左右

用coppersmith求小根

> exp.sage


-------------已经到底啦！
-------------

## flag

本题公开题解中未见 flag 明文。
