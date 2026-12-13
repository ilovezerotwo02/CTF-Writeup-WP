---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: ezCsky
方向: 逆向
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、https://cloud.tencent.com/developer/article/2477739、https://c4skg.github.io/posts/8ead8f3/、https://viol1t.com/2024/12/15/2024年CISCN-长城杯初赛wp/、https://hcnote.cn/2024/12/25/12056.html、附件 ezCsky
抓取时间: 2026-12-13
完整度: 完整
---

# ezCsky · 长城杯 2024 初赛

## 题面

> 某个新能源汽车使用了国产的交叉编译链对tbox的固件程序进行了编译，你能通过逆向发现其中的秘密吗？

- 解出数：526
- 分值：50

## 附件

`ezCsky.zip`（3,535 B），解包后为单个 ELF 可执行文件 `ezCsky`（8,544 B）。

架构为 **CSKY**（国产中天微/阿里平头哥的指令集），x86 版 IDA 默认认不出来。

## 分析

本题解出数 526，属简单题。难点只有一个：**用什么工具打开 CSKY 架构的 ELF**。

### 打开文件

两条路都验证过：

- **IDA 8.3 / 9.0 自带 CSKY 处理器模块**：加载时在处理器类型里选 CSKY 即可（有的版本需要先在 `cfg` 里开启）。
- **社区插件 `mcore.dll`**：`https://github.com/MotoFanRu/M-CORE_IDA-Pro/blob/master/mcore.dll` ，放进 IDA 的 `plugins` 目录。viol1t 篇用的就是这条。

打开后能看到残留的符号名，其中几个直接写着 `rc4c_crpyt`（拼写就是如此），以及 `check`。这就把加密算法暴露了：**标准 RC4**。

### 找 key 与密文

在 `rodata`（IDA 里是 `.rodata` / 字符串窗口 `shift+f12`）里能找到 key 字符串：`testkey`。密文则是 `check` 函数里一个 42 字节的数组常量。

### RC4 解密

按标准 RC4（KSA + PRGA）用 `testkey` 解那 42 字节，得到的却不是可读 flag —— 但**末位是 `0x7d`，即 `}`**，说明长度和末尾都对，只是还差一层变换。

对头部做验证：RC4 输出的前 4 字节是 `0a 0d 06 1c`，而正确的 flag 头是 `flag`（`66 6c 61 67`）。逐位异或：

```
0a ^ 66 = 6c  ('l')
0d ^ 6c = 61  ('a')
06 ^ 61 = 67  ('g')
1c ^ 67 = 7b  ('{')
```

于是 `rc4_out[i] ^ flag[i] = flag[i+1]`，即 `flag[i+1] = rc4_out[i] ^ flag[i]`。反过来从后往前推更稳：`flag[i] = rc4_out[i] ^ flag[i+1]`。末位已知是 `}`，因此可以**从倒数第二位开始倒序还原**。

这也解释了为什么 RC4 直接解出来是乱码：`check` 里还有一层 XOR，且这一层的操作数就是相邻字节。

### 还原

```python
cipher = [0x0a,0x0d,0x06,0x1c,0x1f,0x54,0x56,0x53,0x57,0x51,0x00,0x03,0x1d,0x14,
          0x58,0x56,0x03,0x19,0x1c,0x00,0x54,0x03,0x4b,0x14,0x58,0x07,0x02,0x49,
          0x4c,0x02,0x07,0x01,0x51,0x0c,0x08,0x00,0x01,0x00,0x03,0x00,0x4f,0x7d]
for i in range(len(cipher) - 1, 0, -1):
    cipher[i - 1] ^= cipher[i]
print(''.join(chr(b) for b in cipher))
```

上面这段是 viol1t / c4skg 给出的写法：循环从 `len-1` 递减到 `1`，每次把 `cipher[i-1] ^= cipher[i]`。效果等价于 `flag[i] = rc4_out[i] ^ flag[i+1]`（末位 `cipher[-1]` 保持不变即为 `}`），一次遍历完成倒序还原。

注意这里的 `cipher` 数组已经是 **RC4 解完的结果**，不是原始 42 字节密文。腾讯云篇给的原始密文是：

```python
[0x96,0x8F,0xB8,0x08,0x5D,0xA7,0x68,0x44,0xF2,0x64,0x92,0x64,0x42,0x7A,0x78,
 0xE6,0xEA,0xC2,0x78,0xB8,0x63,0x9E,0x5B,0x3D,0xD9,0x28,0x3F,0xC8,0x73,0x06,
 0xEE,0x6B,0x8D,0x0C,0x4B,0xA3,0x23,0xAE,0xCA,0x40,0xED,0xD1]
```

用 `testkey` 走 RC4 即得上面那份 `cipher`。幻城篇还贴了完整的 RC4 KSA/PRGA Python 模板。

## 解题步骤

1. 解包 `ezCsky.zip`，`file` 确认是 CSKY 架构 ELF。
2. 用 IDA 加载，处理器选 **CSKY**（或装 `mcore.dll` 插件）。符号里能看到 `rc4c_crpyt`、`check`。
3. 在字符串窗口找 key：`testkey`；在 `check` 里找 42 字节密文数组。
4. 写 RC4（KSA + PRGA）用 `testkey` 解 42 字节，得到 42 字节中间量（末位 `0x7d` 即 `}`）。
5. 做倒序异或还原：

   ```python
   a = [10, 13, 6, 28, 31, 84, 86, 83, 87, 81, 0, 3, 29, 20, 88, 86, 3, 25,
        28, 0, 84, 3, 75, 20, 88, 7, 2, 73, 76, 2, 7, 1, 81, 12, 8, 0, 1, 0, 3, 0, 79, 125]
   for i in range(len(a) - 1, 0, -1):
       a[i - 1] ^= a[i]
   print(''.join(chr(b) for b in a))
   ```

6. 得到 `flag{d0f5b330-9a74-11ef-9afd-acde48001122}`。

## Flag

```
flag{d0f5b330-9a74-11ef-9afd-acde48001122}
```

**双源确证**：

- C4skg《2024年第十八届全国大学生信息安全竞赛（长城杯）WP》 https://c4skg.github.io/posts/8ead8f3/
- viol1t《2024年CISCN&长城杯初赛wp》 https://viol1t.com/2024/12/15/2024年CISCN-长城杯初赛wp/

两篇独立给出的 flag 完全一致。

## 参考

- 题面基准：https://github.com/CTF-Archives/2024-CCB-CISCN-Quals
- C4skg：https://c4skg.github.io/posts/8ead8f3/
- viol1t：https://viol1t.com/2024/12/15/2024年CISCN-长城杯初赛wp/
- 腾讯云 ZeroPointZero：https://cloud.tencent.com/developer/article/2477739
- 幻城云笔记（含完整 RC4 模板）：https://hcnote.cn/2024/12/25/12056.html
- M-CORE IDA 插件（mcore.dll）：https://github.com/MotoFanRu/M-CORE_IDA-Pro/blob/master/mcore.dll
- 附件：`题目/ezCsky/attachments/ezCsky.zip` → `ezCsky`
