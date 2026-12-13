# PAC（第19题 Pwn）

附件是一个 AArch64 的裸机镜像，不是 Linux 下的 ELF，跑在 qemu-system-aarch64 的 virt 机器上。这意味着没有 libc、没有系统调用、没有 GOT 和 PLT，所有输入输出全靠程序自己写的 UART 驱动。程序实现了一个任务表加上两个命令的交互。

寻址方式是 base 加上 0x1a0 再加上索引乘八。base 加 0x20 到 base 加 0x1a0 这段是任务槽区，0x1a0 往后是元数据。

漏洞出在两个命令解析索引的方式不一致。PEEK 用的是有符号十进制解析器，接受负数，下界是负的 0x30，也就是能访问到 base 加 0x20。POKE 用的是十六进制解析器，完全不检查符号，输入 0xffffffffffffffd6 会被当成负的四十二。

两条路都能读写整个槽区，而 Pointer Authentication 保护的那个代码指针字段正好住在里面。

PAC 的机制是 pacia 在指针的高十六位写入一个签名，签名来自 QARMA 用 cookie、指针本身和 modifier 算出来的结果。autia 在跳转前校验这个签名，不对就把指针变成无效值。

程序只对写入做 pacia，读取没有校验，校验被索引越界绕过。所以只要能读到一对已经被签名过的指针，就能把这一对整体复制到别的槽位去，签名跟着一起走，完全不需要知道 cookie 是多少。

具体做法是先用 PEEK 把槽零那个 export descriptor 里的已签名指针读出来。实测这个值是 0x4a6c000040001080，拆开就是指针部分 0x40001080 和签名部分 0x4a6c。modifier 是 base 本身，也就是 0x41a4c000。

然后把这个完整的六十四位值用 POKE 写进槽一的函数指针字段。POKE 的索引用负四十二的十六进制形式，也就是 0xffffffffffffffd6。再把槽一的 argv 改成我们想要的两个参数，第一个是字符串 XCAP 加 at 符号，第二个是 cookie 的占位值。触发槽一执行时，程序认可那个签名，直接跳到 h_export，而参数已经完全由我们控制。

最后把参数调成读 /flag，就能拿到内容。

AArch64 是小端，字符串 "XCAP@" 在内存里是 40 50 41 43 58，读成六十四位整数是 0x4050414358。验证的时候看到 0x0000004050414358 才是对的。我一开始把字节序搞反了，程序跳到 h_export 之后立刻崩。

签名保护的语义是"这个指针加上这个签名是一对"，只要指针不变，签名就一直有效。有任意读的情况下，PAC 退化成一个可以被复制的标签，而不再是一道门。

```python
def poke(idx_hex, value):
    send(f"POKE {idx_hex} {value:x}")

def peek(idx_dec):
    send(f"PEEK {idx_dec}")
    return int(recv_hex(), 16)

signed = peek(-0x30)
print(f"pacia(h_export, base) = {signed:#018x}")

poke("0xffffffffffffffd6", signed)
poke("0xffffffffffffffd7", 0x4050414358)
poke("0xffffffffffffffd8", 0x2d8a7b761aa90f2d)

send("RUN 1")
print(recv_all())
```

flag 值：flag{23924c1b-c5f8-4c8f-aa11-83ab407146b5}
