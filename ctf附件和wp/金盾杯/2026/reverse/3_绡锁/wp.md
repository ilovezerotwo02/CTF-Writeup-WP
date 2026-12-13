# 绡锁（第3题 Reverse）

jadx 打开 APK，LockVerifier 的 verify 方法只做一件事，把 maze.pack、stage1.vm、stage2.vm.enc 和用户输入的 flag 四个字节数组一起交给 NativeLock.verify。真正的校验全在 lib 目录下的 libsilkcore.so 里，三个架构各有一份，内容一致。

用 readelf 看动态符号，没有 JNI_OnLoad，直接就是 Java_com_silk_lock_NativeLock_verify，内部跳到 sub_4C20。

 JNI 的参数个数。Java 声明里是五个参数，但汇编里对 rdx、rcx、r8、r9 四个寄存器全都做了非空检查，而且 r9 指向的那块内存被当作二十九字节的输出缓冲区。实际签名是六个参数，多出来的那一个是 jclass thiz。差这一个参数，用 Unicorn 模拟的时候 r9 会是垃圾值，verify 直接返回零，整个过程静默失败，什么提示都没有。

SO 的加载方式：这个文件只有一万七千多字节，但 .text 段的虚拟地址一直顶到 0x7a50。我一开始按 base 加虚拟地址的方式去读文件，拿到的全是零，JNI 调用链完全走不通。正确做法是遍历 PT_LOAD 段，用 p_offset 定位文件内容、用 p_vaddr 定位加载位置，逐个段写进模拟器。跳过 JNI 的五个调用和 malloc、calloc、free、memset、memcpy 之后，不需要 Android 运行时就能跑通整个 verify。

核心逻辑分三个阶段。

Stage 0 是迷宫。maze.pack 的头四字节是 MZ13，后面跟着四张 9x9 的网格。每格的解码是先把原始字节按 tag 乘三加一对七取模的位数循环右移，再异或 tag 乘十九加一百六十七对二百五十六取模的结果。tag 是那张网格的编号。解出来之后 BFS 找从左上到右下的路径，转成方向串，再按方向加连续步数的形式编码，D41 L71 R97 U19，最后哈希成 witness。

Stage 1 是十六块、每块十条指令的自修改虚拟机。块与块之间用 HMAC-SHA256 解封，密钥材料是 SEAL4 前缀拼上当前块的头部和索引。因为每块的密钥依赖前面的执行轨迹，所以必须顺序跑，不能并行展开。

Stage 2 是解密出来的约束流，两族记录，都在约束 flag 里那二十四个十六进制半字节。

第一族是十七条 sbox 记录，每条八字节。结构是标签、组号、槽位、一个十六位小端乘数、一个四位旋转量、一个加数、一个期望输出。约束的形式是把某个值取四位旋转、加上加数、再加上乘数乘以另一个值，取低四位之后异或，过一张 sbox 表应该等于期望输出。这条能直接反解，把期望输出过逆表、减掉已知项就得到未知的那个位置。

第二族是十二条多项式记录，形如两个乘积相加再配一个直接项，模二百五十七等于目标值。这里有个要命的地方：两段是相加，不是相乘。我最初按相乘建模，枚举出来零解，卡了很久。回头看了 0x64aa 处的指令是 add %edi, %esi，才意识到写错了。改成相加之后唯一解立刻出现。

求解过程是用第一族的降序链先定一批半字节，每条链只需要两个种子就能推出整条，再用第二族的交叉剪枝。枚举完剩下唯一候选，回灌到模拟器里跑 verify，返回一，而且内部算出的九十六位 SPN seal 二十四个字节逐字节匹配。

不是"解出来的字符串看起来像 flag"，而是让原始 SO 点头。前面所有约束求解都可能给出多个候选，只有回灌真二进制才能确认。

```python
for seg in ELFFile(open("libsilkcore.so", "rb")).iter_segments():
    if seg["p_type"] == "PT_LOAD":
        uc.mem_write(seg["p_vaddr"], seg.data())

uc.mem_map(STACK, 0x20000)
uc.reg_write(UC_X86_REG_RSP, STACK + 0x10000)

for name, addr in (("malloc", 0), ("calloc", 1), ("free", 2),
                   ("memset", 3), ("memcpy", 4)):
    uc.hook_add(UC_HOOK_CODE, make_stub(addr), begin=STUB_BASE + addr * 16,
                end=STUB_BASE + addr * 16 + 16)

ret, seal = emu_verify(uc, maze, stage1, stage2, flag_bytes)
assert ret == 1
assert seal == EXPECTED_SEAL
```

flag 值：flag{b7e2c94d18a605f3d7c4e891}
