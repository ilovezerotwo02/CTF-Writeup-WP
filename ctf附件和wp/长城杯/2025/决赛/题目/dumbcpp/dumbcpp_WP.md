---
赛事: 第三届「长城杯」网数智安全大赛（防护赛）总决赛（第十九届 CISCN 创新实践能力赛）
年份: 2026
阶段: 决赛
题目: dumbcpp（别名 UnityCore）
方向: Reverse（Unity il2cpp · Themida 脱壳 · AES 参数动态提取）
来源:
  - Gypsophilazj《2026长城杯决赛 dumbcpp 题目复现》2026-07-17 https://gypsophilazj.github.io/2026/07/17/2026长城杯决赛dumbcpp题目复现/
  - lrhtony《2026 长城杯 决赛 部分Writeup》2026-07-03 https://lrhtony.cn/2026/07/03/CCB-2026-Final
抓取时间: 2026-12-13
完整度: 完整
---

# dumbcpp（别名 UnityCore）

> **命名说明**：两篇独立题解指向**同一道题**——关键函数都是 `xYz987$$check_input`，AES key 都是
> `asdfg65432`（补 `0` 到 32 字节），IV 都是 `1234567890ABCDEF`，flag 也一致。
> Gypsophilazj 称其为 **dumbcpp**，lrhtony 称其为 **UnityCore**。本目录以 `dumbcpp` 为主名，
> `题目\UnityCore\` 作为别名目录保留。

## 一、题目形态

附件解压：Unity 引擎工程，含 `GameAssembly.dll` + `global-metadata.dat`（`il2cpp_data`），
判定为 il2cpp 后端。目标：找出输入校验逻辑，输入正确串得到 flag。

关键校验函数：

```
xYz987.check_input        // GameAssembly.dll+28C115 起
```

## 二、第一道墙：GameAssembly.dll 加了壳

```bash
Il2CppDumper.exe GameAssembly.dll global-metadata.dat out/
```

直接 dump **失败**。`DIE`（Detect It Easy）查壳发现 `GameAssembly.dll` 有壳 —— 现场没见过这个签名
（另一篇判为 **Themida**）。52pojie 常见的 Themida 脱壳工具都不成功。

## 三、绕过反调试：ScyllaHide

程序有反调试，CE 直接附加会失败且程序自动退出。两篇题解一致给出的解法：

```
x64dbg 加载 → 装 ScyllaHide 插件，勾选常用反调试绕过项 → 程序正常运行
```

## 四、脱壳：Magicmida64

找到能脱掉 `GameAssembly.dll` 里 Themida 壳的工具 **Magicmida64**（lrhtony 侧记法为
「运行中直接 dump + Scylla 重建 IAT」，思路一致：**动态 dump，不要静态 patch**）。

脱壳后再跑一次 Il2CppDumper，**dump 成功**，导入 IDA 即有可读符号与伪代码。

## 五、check_input 的汇编级还原

CE 里只能看汇编，先靠函数名猜语义，再逐条读：

```asm
; —— 参数判空 ——
GameAssembly.dll+28C115 - mov [rsp+10],rbx
GameAssembly.dll+28C124 - push r14
GameAssembly.dll+28C126 - sub rsp,30
...
; —— 取输入框文本并 Trim ——
GameAssembly.dll+28C1E8 - call System.String.Trim
GameAssembly.dll+28C1ED - mov r14,rax
; —— 长度必须等于 42 ——
GameAssembly.dll+28C1F9 - cmp dword ptr [rax+10],2A { 42 }
GameAssembly.dll+28C1FD - jne GameAssembly.dll+28C2CB      ; 不等 -> ShowWrong
; —— 100000 次空循环（拖时间 / 反调试干扰）——
GameAssembly.dll+28C210 - mov rcx,[GameAssembly.dll+12E2388]
GameAssembly.dll+28C244 - inc esi
GameAssembly.dll+28C246 - cmp esi,000186A0 { 100000 }
GameAssembly.dll+28C24C - jl  GameAssembly.dll+28C210
; —— 取真实 key ——
GameAssembly.dll+28C253 - call xYz987.GetRealKey
GameAssembly.dll+28C25B - mov r8,rax
; —— AES 加密输入 ——
GameAssembly.dll+28C264 - call xYz987.AESEncrypt
GameAssembly.dll+28C269 - mov rdx,[rdi+30]                  ; rdx = 目标密文 String
; —— 逐字节比对 ——
GameAssembly.dll+28C27F - mov ecx,[rdx+18]
GameAssembly.dll+28C282 - cmp [rax+18],ecx                 ; 长度比对
GameAssembly.dll+28C291 - movzx r8d,byte ptr [rcx+rax+20]
GameAssembly.dll+28C29F - cmp r8b,[rcx+rdx+20]             ; 逐字节 cmp
GameAssembly.dll+28C2A4 - jne GameAssembly.dll+28C2AE
; —— 全等则 ShowRight ——
GameAssembly.dll+28C2BF - call xYz987.ShowRight
```

要点：**输入长度固定 42**；输入的明文被 AES 加密后与程序内置密文**逐字节**比较。

## 六、GetRealKey：读两段数据拼接后 `Debug.Log`

```asm
xYz987.GetRealKey:
+28BC1F - call System.Text.StringBuilder..ctor
+28BC24 - mov rdi,[rbp+38]                 ; 源数组 A
+28BC55 - movzx edx,word ptr [rdi+rdx*4+20] ; 按 4 字节步长取 uint16 -> Append
+28BC65 - mov rcx,[rbp+40]                 ; 源 String B
+28BC75 - lea edx,[r9+03]                  ; Substring(3, 5)
+28BC7D - call System.String.Substring
+28BC94 - call System.Text.StringBuilder.Append
+28BCBC - call System.String.Concat
+28BCDE - call UnityEngine.Debug.Log       ; ★ 把 key 打进日志
```

**取巧点**：`GetRealKey` 会 `UnityEngine.Debug.Log` 打出 key。Unity 默认日志路径：

```
C:\Users\<用户>\AppData\LocalLow\DefaultCompany\<游戏名>\Player.log
```

正常跑一次程序到该函数，直接读日志就能拿到 key，不必动调。

## 七、AESEncrypt：标准 AES，难点在 IV

```asm
xYz987.AESEncrypt:
+28B4B3 - call System.Security.Cryptography.Aes.Create
+28B4FA - call System.String.PadRight        ; key 补到长度 48? -> 实际支取 32
+28B514 - call System.String.Substring       ; 截 32 字节
+28B539 - call <set_Key>
+28B5D5 - mov edx,1                          ; Aes.Mode = 1 (CBC)
+28B5FB - mov edx,2                          ; Aes.Padding = 2 (PKCS7)
+28B61F - call <get_IV>                      ; ★ IV 来源需动态取
+28B669 - call <CreateEncryptor>
+28B697 - call System.IO.MemoryStream..ctor
+28B6DD - call System.Security.Cryptography.CryptoStream..ctor
+28B71D - call <GetBytes>                    ; 明文 -> bytes
+28B756 - call CryptoStream.Write
+28B769 - call CryptoStream.FlushFinalBlock
+28B78D - call MemoryStream.ToArray
```

算法是**标准 AES**（`Aes.Create` + Mode=1/CBC + Padding=2/PKCS7），没有魔改。
难点是 **IV 在静态反编译里追不到来源**（写在某个结构体里，IDA 伪代码看不出写入点）。

### 动态取 IV

关键调用点的汇编：

```asm
+28B61F - mov r8, [v31->klass->vtable._9_get_IV.methodPtr]
```

Windows x64 调用约定：参数 1→`RCX`、2→`RDX`、3→`R8`、4→`R9`，返回值→`RAX`。
所以 `get_IV()` 的返回值（即 IV 的 String 对象）在 **`RAX`**。

在 x64dbg 里对 `GameAssembly.dll+28B643` 下断点，输入 42 字符走流程，命中后：

```
RAX = 0000017840126700        ; 这是 String 对象的「内容地址 - 0x14」
```

il2cpp String 内存布局：

```
string 内容地址 - 0x14 = string 对象头
数组 + 0x18 = 长度
数组 + 0x20 = 数据区
```

所以读 `RAX + 0x20` 处的字节：

```
31323334353637383930414243444546
```

即 IV = **`1234567890ABCDEF`**。

## 八、取密文

`check_input` 的 IDA 反编译在此处有问题，回汇编看比对点：

```asm
+28C29F - cmp r8b,[rcx+rdx+20]
```

`rcx+rdx+0x20` 就是**密文数据区**地址（`rdx` = 目标 String，`+0x20` = 数据区，`rcx` = 索引）。
在该地址下断点（或断在 `+28C269 mov rdx,[rdi+30]` 后）取 48 字节密文。

## 九、解密

```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

key = b"asdfg65432".ljust(32, b"\x00")   # AES-256，补 0
iv  = b"1234567890ABCDEF"
ct  = bytes.fromhex("<rcx+rdx+0x20 处取到的密文>")

pt = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), 16)
print(pt)
```

## 十、Flag

```
flag{cc697aa6-42b6-4341-9bed-6b5cc5c603fd}
```

两篇独立题解给出同一 flag，互相印证。

## 十一、要点提炼

1. **il2cpp 题第一道墙往往是壳，不是 il2cpp。** 先 `DIE` 查壳，别急着怀疑 Il2CppDumper 配置。
2. **反调试不要硬刚**：x64dbg + ScyllaHide 在 Unity il2cpp 题上成功率很高。
3. **脱壳用动态 dump**（Magicmida64 / 运行中 dump + Scylla 重建 IAT），不要静态 patch 壳。
4. **`Debug.Log` 是逆向题的常见漏点**：`GetRealKey` 把 key 打进 `Player.log`，读日志比动调快。
5. **IDA 的「寄存器提示」+ 函数入口断点**是取 AES 参数的最短路径；静态追不到就动态读返回寄存器。
6. **il2cpp String 布局**（`content-0x14` 是对象头、`+0x18` 长度、`+0x20` 数据）是这类题的基本功。
7. 反编译错的函数**回汇编看**——`check_input` 的比对点就是伪代码失真处。

## 参考

- Gypsophilazj《2026长城杯决赛 dumbcpp 题目复现》<https://gypsophilazj.github.io/2026/07/17/2026长城杯决赛dumbcpp题目复现/>
- lrhtony《2026 长城杯 决赛 部分Writeup》<https://lrhtony.cn/2026/07/03/CCB-2026-Final>
