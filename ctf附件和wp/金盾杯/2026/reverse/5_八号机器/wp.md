# 八号机器（第5题 Reverse）

file 说它是静态链接的 x86-64 ELF，但 readelf -S 一个节头都没有，整个镜像只有一个可读可写可执行的 LOAD 段，范围是 0x400000 到 0x421461。单 RWE 段加上无节表，这是手写虚拟机的典型外壳。

顺着入口往下找，解释器在 0x410a6d，前面 0x4004f9 有一张六十四项的跳转表，字节码从 0x410bfd 开始。0x4000f9 到 0x4004f9 是 1024 字节的密钥流。

指令解码是这样的：取字节码当前位置的字节，和密钥流对应位置异或，然后只留低六位当作操作码。密钥流的索引是相对字节码起点的偏移对 1024 取模，不是绝对地址。这一点很容易写错，写成绝对地址之后整条流水线一条指令都解不对，VM 完全不动作，但也不报错，你会以为是别的地方有问题。

指令集一共二十五条。装载类有 SETA、SETB、SETP，把立即数放进三个寄存器。算术类有 ADD、SUB、XOR_B、MUL、AND、XOR，操作数可以是立即数也可以是寄存器。内存类有 LDQ、STQ、LDB，ptr 当偏移用，基址是 0x4006f9。还有一个影子寄存器组 d，用 SETD、LDD、XORD 访问。位操作有 ROL 和 ROR，控制流有 JEZ、JNZ、JMP，最后是 HALT。所有量都是六十四位无符号，内存按小端。

算法核心是两张 2048 项的置换表，分别在 0x4016f9 和 0x4096f9，加上一个 30 字节的掩码和 0x4000f1 处的一个常数。链式迭代是这么写的，每步先把这个值右移五位、和 0x7ff 相与当作查表下标，取出表项之后先异或再左旋十三位，最后加上常数并截断到六十四位。

```python
def chain(d, T, C, n):
    for _ in range(n):
        d = rol(d ^ T[ror(d, 5) & 0x7FF], 13)
        d = (d + C) & M64
    return d
```

两张表都是置换，可以建逆映射。chain 里的查表下标是当前 d 右移五位算出来的，不是表的下标本身。所以反解不能简单地"逆着走"，而必须知道每一步的 d 是多少。好在整条链是逐字节独立的，每个字符只和掩码里对应的那个字节相关，所以可以直接对每个位置枚举 256 个候选，正向跑一遍，再和目标比对。

两张表互为交叉验证。某个候选字节在 T1 上跑出来的结果对上了，还得在 T2 上也对上，才能确认。这样每个位置都唯一确定，拼起来正好二十九字节，以 flag 左花括号开头、右花括号结尾。

读不懂虚拟机的会一直卡在"这是一个静态链接的普通程序"这个错误认知上。

```python
import struct

D = open("machine8.elf", "rb").read()
M64 = (1 << 64) - 1

def u64(va):
    return struct.unpack("<Q", D[va-0x400000 : va-0x400000+8])[0]

T1 = [u64(0x4016f9 + 8*k) for k in range(2048)]
T2 = [u64(0x4096f9 + 8*k) for k in range(2048)]
MASK  = D[0xb3 : 0xb3+30]
CONST = u64(0x4000f1)

def rol(x, n):
    n &= 63
    return ((x << n) | (x >> ((64 - n) & 63))) & M64

def ror(x, n):
    n &= 63
    return ((x >> n) | (x << ((64 - n) & 63))) & M64

def chain(d, T, C, n):
    for _ in range(n):
        d = rol(d ^ T[ror(d, 5) & 0x7FF], 13)
        d = (d + C) & M64
    return d

out = bytearray()
for pos in range(29):
    for cand in range(256):
        d = cand ^ MASK[pos]
        a = chain(d, T1, CONST, 37)
        b = chain(d, T2, CONST, 41)
        if a == TARGET_A[pos] and b == TARGET_B[pos]:
            out.append(cand)
            break
print(bytes(out))
```

flag 值：flag{112fb8b051eaf38927e35e69}
