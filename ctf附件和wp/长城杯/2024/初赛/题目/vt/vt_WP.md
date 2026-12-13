---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: vt
方向: 逆向
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、https://cn-sec.com/archives/3845372.html、附件 re.exe
抓取时间: 2026-12-13
完整度: 完整
---

# vt · 长城杯 2024 初赛

## 题面

> 代码虚拟化

- 解出数：0
- 分值：500

本题**零解出**，全场最难。题面四个字只是方向提示，真正的难点在于样本本身高度混淆。

## 附件

`vt.zip`（34,378 B），解包后为 `re.exe`（103,424 B），PE 可执行文件。

## 分析

### 第一层骗局：假壳

`DIE`（Detect It Easy）对该样本报出一大堆保护壳：UPX、VMProtect、WinLicense 等等。**全是假的** —— 这些壳标记来自样本里伪造的节区名。

实际检查节区可执行属性与内容：

- 有意义的指令只存在于 `.text` 与 `UPX0` 两节
- `.vmp0`、`.winlice` 等节**没有任何实际代码**，是纯空段

所以本题**不是虚拟机保护题**，尽管题面叫「代码虚拟化」。这是第一层误导。

### 第二层：花指令

直接运行程序会闪退；在调试器里运行则陷入死循环（反调试，见后）。先把花指令清掉。

用 IDC 脚本按特征码批量 patch。八类特征：

| # | 特征码 | 处理 |
| --- | --- | --- |
| 1 | `0F 84 01 00 00 00`（`jz +1`） | 跳过 1 字节，nop 之（样例 `0x401599` → `0x40159F+1`） |
| 2 | `0F 84 02 00 00 00`（`jz +2`） | 同上，按偏移 nop |
| 3 | `0F 84 08 00 00 00`（`jz +8`） | 同上 |
| 4 | `0F 8D 06 00 00 00`（`jge +6`） | 前 2 字节改 `ud2`，后 4 字节 nop（保守做法，不强行改跳转） |
| 5 | `E9 06 00 00 00 00`（`jmp +6`，多一个 `00` 防误报） | 同上 |
| 6 | `EB E9`（`jmp -23`） | 前 2 字节 `ud2` + 后 4 字节 nop |
| 7 | `3C E9`（`cmp al, 0E9h`） | 同上 |
| 8 | 特殊点 | `0x413824` 的 `jmp qword ptr cs:45BF481Dh` 非法，交叉引用显示 `0x413826` 有跳入 → 前 2 字节 `ud2`；`0x41669E` 两字节 `00` → nop；`0x41878D` → `ud2` + 9 字节 nop（否则干扰 `sub_418779`） |

patch 后另存为 `re-new1.exe`，IDA 能把大部分函数恢复出来，剩下的手动按 `P` 创建。

### 第三层：语义混淆

清完花指令后，反编译出来的代码仍然又长又乱，因为存在大量「恒真/恒假分支」。

**关键发现**：样本里有一块区域，字节内容固定是 `0`–`9` 这十个常数，且**只读不写**。也就是说 `movsx ecx, cs:byteN` 这种指令取到的永远是同一个数。

于是做两步：

1. 把这块区域的字节重命名为 `byte0` … `byte9`。
2. 把 `movsx ecx, cs:byteN`（7 字节）改成 `mov ecx, N`（5 字节）+ 2 字节 nop。

改完之后，**IDA 的常量折叠机制会自动把这些分支判成永真或永假，不可达分支被自动清除**，反编译体积骤减。

> 这是本篇题解的核心 hack 技巧：`把 movsx ecx, cs:_2 改成 mov ecx, 2，让 IDA 自己算出来，就能自动去掉不可达分支。`

另外三个高频辅助函数，用 IDC 把 `call` 直接换成对 `rax`/`eax` 的操作：

- `sub_41307D` = `return arg1`
- `sub_413162` = `return num1`
- `sub_4131D6` = `return arg2`

反编译体积再减一半。

还有一批 `func_` 前缀的函数（`func_LoadLibrary`、`func_GetModuleHandle`、`func_GetProcAddress`），实质是多层跳转包裹（例：`func_LoadLibrary` 走 `sub_401DFC` → `sub_401ACD` → … → `sub_418779`），同样可折叠。

### 第四层：反调试

两处：

1. 直接调 `IsDebuggerPresent`，为真则进死循环。
2. 再调 `sub_41992F`（内部函数 `IsInDebugger`），返回 0 则**触发除零异常**退出。

`IsInDebugger` 的实现：

- 先 `CreateProcess` 起一个子进程，取其退出码；退出码非 0 就直接返回（表示当前未被调试）。
- 另起一个线程，检查 `Dr7` 寄存器判断是否设了硬件断点，若设了则**清空所有硬件断点**。
- 最后间接调用 `IsDebuggerPresent`。

对抗办法：在 `IsInDebugger` 返回处下断改返回值，或直接 patch 掉除零。

### 真正的核心逻辑

清了混淆后，`sub_4098F0` 就是 `main`。

- `a3` 在 `argc == 3` 时为 `20`，否则 `21`。
- `sub_4133F3` 是自研的 VM 函数：把两个参数做运算得到 opcode 再执行（这就是题面「代码虚拟化」的真实含义 —— 一个很小的自定义 VM 解释器，不是商业壳）。
- `sub_4133F3` 返回 1 才进入 `sub_40885A`（`VerifyInput`）。

动态调试得出关键约束：程序需要 **3 个参数**；`DebugActiveProcess` 返回非 0 才进 `main` 的第 92 行。也就是说 —— **第 3 个参数必须是一个正在运行的进程 PID**。程序会 attach 到这个 PID 上，用来检测自己是否被调试（attach 成功说明自己是「被调试方」的反面……实际是拿目标进程作为「我是正常进程」的凭证）。

### VerifyInput

`sub_40885A`：

- `v0` = 第 2 个参数的长度，转成字节数组。
- **只支持大写字母**（小写字母无法转换，直接失败）。
- `cipher` 数组初值固定；第 65–68 行是一个循环，每次的 `v7` 是定值，共 48 个。
- 48 个 `v7` 与输入的前两字节做异或，结果过 `sub_407E53`（`ModifiedCRC32`）。
- 若结果等于 **`0xF703DF16`**，则解密并输出 flag。

反解：动态调试 dump 出那 48 个 `v7`，再爆破 2 个字节（两字节、且限定大写字母，空间极小）。爆破得到第 2 个参数为 **`79BC`**。

### 拿到 flag

开任意一个进程（如 `notepad.exe`）取其 PID，然后：

```
re.exe 79BC <PID>
```

输出：

```
flag{MjExNTY3MzE3NTQzMjI=}
```

## 解题步骤

1. `file re.exe` / DIE 检查，发现报告的一堆壳（UPX/vmp/winlice）都是伪节区名，实际代码只在 `.text` 与 `UPX0`。**确认不是虚拟机保护**。
2. 写 IDC 脚本按八类特征码 patch 花指令（见上表），另存 `re-new1.exe`。
3. 在 IDA 里对十六进制视图定位那块「固定 0–9 常数、只读不写」的区域，重命名为 `byte0`…`byte9`。
4. 用 IDC 把 `movsx ecx, cs:byteN`（7 字节）改写为 `mov ecx, N` + 2 字节 nop，让 IDA 常量折叠自动清除不可达分支。
5. 把 `sub_41307D`/`sub_413162`/`sub_4131D6` 的 `call` 替换为对寄存器的直接操作（`return arg1` / `return num1` / `return arg2`），进一步缩小反编译体积。
6. 处理反调试：patch `IsDebuggerPresent` 分支、patch `IsInDebugger`(`sub_41992F`) 的除零、或在返回处改值。
7. 定位 `sub_4098F0`（main），确认 `argc == 3`、`a3 = 20`、`sub_4133F3`（自研 VM）返回 1 才进 `sub_40885A`。
8. 动态调试确认 `DebugActiveProcess` 返回非 0 才进 main 第 92 行 → 第 3 个参数必须是活跃进程 PID。
9. 分析 `sub_40885A`（VerifyInput）：第 2 个参数只允许大写字母；48 个 `v7` 与输入前两字节异或后过 `ModifiedCRC32`(`sub_407E53`)，目标值 `0xF703DF16`。
10. 动态 dump 48 个 `v7`，爆破 2 字节大写字母组合，得 `79BC`。
11. 起任意进程取 PID，执行 `re.exe 79BC <PID>`，得到 flag。

关键 patch 片段（IDC 风格，对应第八类特殊点）：

```c
// 0x413824: jmp qword ptr cs:45BF481Dh 非法指令，前 2 字节改 ud2
patch_byte(0x413824, 0x0F);
patch_byte(0x413825, 0x0B);
// 0x41669E: 两字节 00 -> nop
patch_byte(0x41669E, 0x90);
patch_byte(0x41669F, 0x90);
// 0x41878D: ud2 + 9 字节 nop，避免干扰 sub_418779
patch_byte(0x41878D, 0x0F);
patch_byte(0x41878E, 0x0B);
```

## Flag

```
flag{MjExNTY3MzE3NTQzMjI=}
```

来源：cn-sec《2024 CISCN x 长城杯初赛Reverse赛题vt Writeup——攻城攻心的混淆大师》 https://cn-sec.com/archives/3845372.html （2025-03-16 转载，原作者 52pojie 账号 VirusCollector，原文发于微信公众号「吾爱破解论坛」）。文中明确写出该 flag 与执行命令 `re.exe 79BC <PID>`。

## 参考

- 题面基准：https://github.com/CTF-Archives/2024-CCB-CISCN-Quals
- cn-sec 转载（原发微信公众号「吾爱破解论坛」，作者 VirusCollector）：https://cn-sec.com/archives/3845372.html
- 附件：`题目/vt/attachments/vt.zip` → `re.exe`
