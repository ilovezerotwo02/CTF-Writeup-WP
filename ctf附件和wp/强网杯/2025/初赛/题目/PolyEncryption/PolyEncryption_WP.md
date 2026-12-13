---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: PolyEncryption
方向: Reverse
来源: https://www.cnblogs.com/watermelonabc/p/19165762, https://github.com/CTF-Archives/2025-qwbs9-quals
抓取时间: 2026-12-13
完整度: 摘要
---

# PolyEncryption / Reverse

## 题面
> I love many languages what should i choose to create a reverse challenge? How about all of it :P

多语言混合题：C# 主体 + 内嵌 Python + Java（JDWP 调试）。

## 分析（Watermelonabc 复现）

### 1. 反编译入口：必须用 ILSpy
`app/polyencrypt.dll` DIE 识别为 .NET。**用 dnSpy 反编译 `Main` 只有 12 行** —— 因为 dll 被编译成了 async 状态机；换 **ILSpy** 能看到 284 行完整逻辑。

### 2. Main 逻辑（类 `Saw`）
- `args.Length != 1` 时打印 `Usage: dotnet saw.dll [input]`，输入是 16 个 hexa 字节；
- `AesManaged` 参数：BlockSize 128 / Mode CBC / Padding PKCS7；
- `k = SHA256(ASCII(typeof(Saw).Assembly.FullName))`；
- `s[1023..1032]` 硬编码 10 个 long：`3207972492 / 1190065579 / 4165979424 / 2693353696 / 3628337899 / 1707638109 / 1003779598 / 2653425729 / 795752593 / 2469382657`；
- `Array.Copy(s, 1017, array, 0, 16)` → `iv = Array.ConvertAll(array, (long x) => (byte)x)`；
- 起 `TcpListener(IPAddress.Loopback, 0)`，`Process.Start("python3", "-m saw <port>")`，环境变量 `PYTHONPATH = Assembly.GetEntryAssembly().Location` —— **即 dll 里嵌着 `saw.py`**；
- 之后 `await Hack(); await Track();` 进入主循环，按 `rr` 分支填 `s[32..35]`；
- `rr == 22` 时发 15 字节 `[0,0,0,15,0,0,0,1,0,1,10,0,0,0,0]` 给 python，`p.Kill()`，把 `s[32..35]` 按 uint 转字节反转后打印 hex 并 `Environment.Exit(0)`。

### 3. 取内嵌文件：DIE 的「扫描/转储全部」
附件里只有 `polyencrypt.dll`，但程序要起 `python3 -m saw`，说明还有文件被藏在 dll 里。用 **Detect It Easy 的内置提取器**（Binary 模式 → 「扫描 / 转储全部」），把提取出的 `.jar` 后缀改成 `.zip`，解压体积最大的 `polyencrypt.dll.9200_2b8c.zip`，得到完整目录：

```
META-INF/
Curse.class            338
Curse.dll             2048
Hack.class             736
polyencrypt.dll      48524
polyencrypt.runtimeconfig.json  242
remote_pdb_LICENSE.txt 1337
remote_pdb.py         3985
run.sh                  69
Saw.class             8823
saw.py                5025
```

### 4. 三进程架构（siestazzz 的补充分析）
- `saw.py` 与 dll 建立 socket，然后以**调试模式**启动 `Saw.class`（Java），把 JDWP 端口传给 Java，再调 `set_trace`；
- `Saw.main` 通过 python 传的端口与 python 通信；Java 里 `bufferedReader.readLine()` 阻塞等 python；
- `Saw.main` 用**反射**拿到 JDWP 端口，赋值给 python 的 `a` 变量，给 `iv` 赋初值，然后休眠；
- python 恢复运行后向 dll 发 `int 0` 和端口 `a`；
- dll 调 `Hack()` 等 python 回信，收到 `\x00\x00\x00\x00`（len=0），然后 `Slash()` 连 JDWP，发 `JDWP-Handshake` 握手，再按 JDWP 协议做 `1-7`（取 fieldIDSize/methodIDSize）、`1-3`（取已加载类）、`2-4`（取字段，记录 `Saw.calc`、`Curse.hack` 的 id）、`2-5`（取方法）；
- `Track` 用 `3-2`（SetValues）把 `Saw.calc` 置 0，让 Java 主循环从休眠中恢复；
- `Crack()` 把 msg 长度 + msg 发给 python，python 做 **AES-CBC 解密**后返回；
- `lol()` 把解密结果补进 `Curse.dll` 的 `0x25C..0x33B` 区段（`curse[:0x25C] + data.ljust(0xDF, b'\x00') + curse[0x33B:]`），落成 `CurseNN.dll`；
- 最后把所有 `CurseNN.dll` dump 下来，反编译即可看到 `Curse.Do` 的完整字节码语义。

### 5. 两套 AES 参数
1. **net ↔ python 通道**（siestazzz 逆向出）：
   - `iv = b"getAgentProperties"[:16]`
   - `key = bytes.fromhex(sha256(b"jdk.internal.vm.VMSupport").hexdigest())`

   用它解出 `Curse.Do` 的每条指令，注释就是题目逻辑（`s[sp] = s[4]`、`s[sp] <<= 8`、`s[sp] &= 4294967295`、`s[sp] >>= 24`、`s[sp-1] |= s[sp]`、`s[1] ^= tmp`、`s[1] ^= s[s[256]]`、`s[256] += 1` 等），本质是一个 **Java 字节码解释器**：把 16 字节输入拆成 4 个 uint32 压栈，用 `s` 数组（256 项 S 盒）做变换，最后 `s[32..35]` 就是输出。

2. **Java ↔ dll 通道**（siestazzz 动调取出）：
   - `iv = 0000000000008CAB20E0EB5D0E419101`
   - `k = F8963561A24B24F219999D30D026F9421CFA89731CAFE47E47560A3AAF557559`（32 字节）

   `Horror` 里做的是 `2-6` 取 `Curse.hack` 的 objectID → `10-1` 读字符串 → AES 解密 → `1-11` CreateString → `3-2` SetValues。也就是说 flag 校验逻辑是通过 JDWP **动态注入**到 `Curse.hack` 字段的（`Curse.magic` 本身是空方法）。

### 6. 静态还原的密码学结构（从 `Curse.Do` 的注释）
- 第一层：每 4 个 uint32 依次做 `<<8`、`&0xFFFFFFFF`、`>>24` 的字节重排；
- 第二层：`s[1] ^= s[s[256]]` + `s[256] += 1` —— 典型的 **RC4 KSA/PRGA 结构**（S 盒 256 项 + 索引累加）；
- 最终和 16 字节常量异或后输出。

### 7. 复现状态
Watermelonabc 只在文中做到「提取出完整目录、可在本地跑起来」，**未给出最终 flag**；siestazzz 走到了「dump 全部 CurseNN.dll、反编译出逻辑」，同样**未给出 flag 明文**。

## 脚本
`extract_die.py`（说明 DIE 提取流程，非自动化脚本）、`decrypt_channel.py`（两套 AES 参数解密通道）。

## flag
公开题解未给出最终 flag 明文。

## 备注
- 本地复现需要 `run.sh` + `saw.py` + `PYTHONPATH` 三者齐备（都在 DIE 提取出的 zip 里）。
- 本机附件里只有 `polyencrypt.dll`，缺失的 jar 需要自行用 DIE 提取（步骤见上）。
- 本题是本场最典型的多语言题：C# 主体、Python socket 通道、Java JDWP 调试注入；AWDU 里也出现过类似结构。
