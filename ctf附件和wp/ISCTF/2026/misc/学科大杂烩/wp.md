# 学科大杂烩 — WP

**Flag：`ISCTF{Sch00l_2026}`**

## 0. 附件

`学科大杂烩.zip` → `小蓝鲨.png` + `作业.txt`

## 1. 伪加密 zip

`unzip` 报需要密码，但压缩包其实是**伪加密**：局部文件头/中央目录的通用标志位 bit0 被置 1。清掉即可解压。

```python
import zipfile, struct
data = bytearray(open('学科大杂烩.zip','rb').read())
for sig, off in ((b'PK\x03\x04', 6), (b'PK\x01\x02', 8)):
    i = 0
    while True:
        i = data.find(sig, i)
        if i < 0: break
        f = struct.unpack_from('<H', data, i+off)[0]
        struct.pack_into('<H', data, i+off, f & ~1)
        i += 4
open('fixed.zip','wb').write(data)
```

## 2. 线索：PNG 的 tEXt 块

`小蓝鲨.png` 尾部有两个 tEXt 块（图像本身只是 logo，没有隐写）：

```
Timetable  XiaoLanSha's Timetable
| 1 | 08:00 | Politics  (ZhengZhi) |
| 2 | 09:00 | History   (LiShi)    |
| 3 | 10:00 | Biology   (ShengWu)  |
| 4 | 14:00 | Chemistry (HuaXue)   |
| 5 | 15:00 | Math      (ShuXue)   |

Biology  Biology Handout - DNA CODE
AAA a | CAA q | GAA G | TAA W
...   （64 个密码子 → 字符的对照表）
```

课表就是**解码顺序**：政治 → 历史 → 生物 → 化学 → 数学。

## 3. 政治：社会主义核心价值观编码

`作业.txt` 全是 24 字核心价值观。注意这个编码的 **A–F 规则**（取自 sym233/core-values-encoder 的 `dist/bundle.js`）：

```js
t[i]<10 ? n.push(t[i])
: 10===t[i] ? (i++, n.push(t[i]+10))   // 诚信 + 第k个词 = k+10
            : (i++, n.push(t[i]+6));   // 友善 + 第k个词 = k+6
i++;
```

词表 `富强民主文明和谐自由平等公正法治爱国敬业诚信友善` 下标 0–11。
所以 `诚信自由`(4+10) 和 `友善爱国`(8+6) **都等于 0xE**——这就是同一明文可以有多个密文的原因，一开始按"两种不同转义"去拆会多出一个字母，卡死在这里。

解出 204 字节：`TGPNPNTPPNNN...`（只有 T/G/P/N 四种字母）。

## 4. 历史：凯撒 ROT13

T↔G、P↔C、N↔A，即 ROT13 后正好变成 **A/C/G/T**：

```
GTCACAGCCAAAGAGGTAAACGTCACAGTAAACGAGGTCACAG...
```

## 5. 生物：DNA 密码子表

按 tEXt 给的对照表三个一组翻译：

```
TeLaISbTeSbITeTeXeCsCfISbXeSbXeBaSbCdSbCdXeEsINoSbSnSbCdSbSnSbXeCsFm
```

## 6. 化学：元素符号 → 原子序数

上面一串正好能完全切成元素符号：

```
Te La I  Sb Te Sb I  Te Te Xe Cs Cf I  Sb Xe Sb Xe Ba ...
52 57 53 51 52 51 53 52 52 54 55 98 53 51 54 51 54 56 ...
```

## 7. 数学：原子序数当十六进制数字拼接

```
34 39 35 33 ... → "49534354467b53636830306c5f323032367d"
```

再做一次 hex → ASCII：

```
ISCTF{Sch00l_2026}
```

## 一把梭

```python
import codecs
W=['富强','民主','文明','和谐','自由','平等','公正','法治','爱国','敬业','诚信','友善']
s=open('作业.txt',encoding='utf8').read().strip()
toks=[W.index(s[i:i+2]) for i in range(0,len(s),2)]
out=[];i=0
while i<len(toks):
    t=toks[i]
    if t<10: out.append(t)
    elif t==10: i+=1; out.append(toks[i]+10)
    else: i+=1; out.append(toks[i]+6)
    i+=1
step = bytes.fromhex(''.join('%X'%x for x in out)).decode()      # 政治
dna  = codecs.encode(step,'rot13')                               # 历史
# codon 表来自 PNG 的 tEXt
txt  = ''.join(codon[dna[i:i+3]] for i in range(0,len(dna),3))   # 生物
# 贪心切元素符号 → 原子序数 → '%x' 拼接 → hex 解码                 # 化学 + 数学
```

## 踩坑记录

- `诚信/友善` 不是两个不同的转义前缀，而是同一个十六进制位的两种随机写法（+10 / +6），这是本题最大的坑。
- 中段结果只有 4 种字母时，先别急着当 DNA，ROT13 之后才是 ACGT。
