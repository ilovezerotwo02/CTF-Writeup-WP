---
赛事: 第三届「长城杯」网数智安全大赛（防护赛）总决赛
年份: 2026
阶段: 决赛
题目: UnityCore
方向: Reverse（il2cpp Unity 游戏 · 脱壳 · AES 静态取密）
来源:
  - lrhtony《2026 长城杯 决赛 部分Writeup》2026-07-03
  - https://lrhtony.cn/2026/07/03/CCB-2026-Final
抓取时间: 2026-12-13
完整度: 完整
---

# UnityCore

- 方向：Reverse
- 附件：`re-UnityCore` 系列（见 Release `re-*` 包；本仓库对应项见决赛 README）
- 比赛：2026-04-28 福建福州，150 队，8 小时

## 题目形态

一个 Unity 打包的 Windows 游戏（il2cpp 后端），要求找出注册码/输入校验逻辑并还原 flag。

## 解题流程

### 1. il2cpp 先试符号还原

```bash
Il2CppDumper.exe GameAssembly.dll global-metadata.dat output_dir
```

作者记录有人**卡在配置项**上——Il2CppDumper 需要正确指定 `GameAssembly.dll` 与 `global-metadata.dat` 的路径（后者常在 `Game_Data/il2cpp_data/Metadata/` 下），以及选择正确的 Unity 版本。配对了才出 `dump.cs` 与 `script.py`。

### 2. 发现加壳，无法直接调试

IDA 打开后：

- 函数体大量是壳代码，il2cpp 的导出函数被包裹；
- 下断点后进程直接退出/反调试。

```bash
DIE.exe UnityCore.exe
```

DIE（Detect It Easy）显示是**没见过的壳**（非 UPX/Themida/VMProtect 的已知签名）。

### 3. x64dbg 脱壳 + ScyllaHide 反反调试

```
x64dbg 加载 → 被检测退出
→ 装 ScyllaHide 插件，勾选常用反调试绕过项
→ 运行到 OEP，直接用 Scylla / x64dbg 的 dump 功能 dump 内存镜像
→ 修复 IAT（或用 Scylla 自动重建）
```

关键：**运行中直接 dump**，不要静态 patch 壳——壳的校验被 patch 掉会导致 dump 出来的代码不完整。

### 4. 重新 Il2CppDumper

对 dump 后的镜像再跑一次 Il2CppDumper，这次能正常输出 `dump.cs`，找到关键函数：

```
xYz987$$check_input
```

（`$$` 是 il2cpp 方法名的分隔符，`xYz987` 是命名空间/类名混淆后的产物。）

### 5. 定位 AES 参数

`check_input` 里做的是 AES 解密后比对，算法本身是标准 AES，密钥需要用**补零**的方式凑到 32 字节（AES-256）。

| 参数 | 取法 | 值 |
|---|---|---|
| key | IDA 反编译悬浮提示显示 key 在 **r8** 寄存器；在函数开头下断点，读 r8 | `asdfg65432` + 补 `0` 到 32 字节 |
| iv | 同法（另一个寄存器） | `1234567890ABCDEF` |
| 密文 | 反编译窗口按 `Tab` 切到文本视图定位密文常量；下断点读 **rdx** | 见下 |

作者的取参技巧值得记：**IDA 的反编译视图会把参数说清楚"在哪个寄存器"**，比盲猜快得多；断点打在函数入口，寄存器还没被覆盖。

### 6. 解密

```python
from Crypto.Cipher import AES

key = b"asdfg65432".ljust(32, b"\x00")
iv  = b"1234567890ABCDEF"
ct  = bytes.fromhex("<rdx 处取到的密文>")

pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
print(pt.rstrip(b"\x00"))
```

## Flag

```
flag{cc697aa6-42b6-4341-9bed-6b5cc5c603fd}
```

## 要点

- il2cpp 题的第一步永远是 Il2CppDumper，配置错了会白折腾半小时。
- 未知壳不要硬刚，**ScyllaHide + 运行中 dump** 是最省时的组合；静态脱壳要处理大量跳转表重定位。
- 取 AES 参数时，IDA 的「寄存器提示」+ 入口断点，比在反编译里猜字符串常量可靠。

## 参考

- lrhtony《2026 长城杯 决赛 部分Writeup》2026-07-03 <https://lrhtony.cn/2026/07/03/CCB-2026-Final>
