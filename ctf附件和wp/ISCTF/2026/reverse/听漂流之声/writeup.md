# ISCTF 2026 — Reverse「听漂流之声」Writeup

## Flag

```
ISCTF{0ld_w0rld_r3b0rn_1n_9_c0l0rs}
```

## 附件与工具

- `听漂流之声-附件.zip`（61.6 MB）：`README.md` + `旧世新生_单文件版.exe`（Unity 6 / Mono，自解压单文件）+ sha256
- 工具：Python（解析内嵌 ZIP）、`dnSpy.Console.exe`（反编译 .NET 程序集）
- 复现脚本：同目录 `solve.py`，用法 `python solve.py 听漂流之声-附件.zip`，**不需要通关、不需要打 259 次击打**

## 一、题面铺了哪些烟雾弹

`README.md` 把玩法写得很细：235+29 格谱面、259 次击打、95 BPM、判定窗从 210 ms 收紧到 95 ms、普通模式 No Fail 关闭，通关后写出 `回响.txt`（16 位回响码 + 九段颜色串 + 配方）与 `档案.flag`（用本次回响码加密的 flag）。还强调：

> 「档案怎么打开，线索在 回响.txt 里」
> 「颜色串 + "|" + 回响码 的 SHA-256 是档案密钥」
> 「谱面、回响、档案，三样东西缺一不可」

看上去必须真的把整段谱面打完。但实际上 **flag 明文在游戏程序集里就能静态算出来**，AES 只是把「已经算好的明文」再封装一次给玩家看。

## 二、拆单文件 exe

`旧世新生_单文件版.exe` 是 PE 存根 + 内嵌 ZIP + 16 字节自定义尾部：

```
... PK 05 06 <EOCD> ... 4f 57 52 55 4e 49 54 59 | e7 21 af 03 | 00 00 00 00
                          "OWRUNITY"       archive size
```

按 EOCD 里的 `cd_size/cd_off` 反推 ZIP 起点：

```python
eocd = exe.rfind(b"PK\x05\x06")
_,_,_,_,cd_size,cd_off,comment = struct.unpack_from("<HHHHIIH", exe, eocd+4)
start = eocd - (cd_size + cd_off)          # 31744 = 0x7c00
inner = zipfile.ZipFile(io.BytesIO(exe[start:eocd+22+comment]))
```

共 151 个条目，是完整的 Unity 游戏目录。关键文件：

```
game/OldWorld_Data/Managed/Assembly-CSharp.dll   70656   ← 全部游戏逻辑
game/OldWorld_Data/StreamingAssets/level.json    47443   ← 谱面（floors/颜色串）
game/OldWorld_Data/Managed/UnityEngine.*.dll
```

因为是 **Mono**（不是 IL2CPP），`Assembly-CSharp.dll` 可以直接用 `dnSpy.Console.exe -o decompiled Assembly-CSharp.dll` 反编译成 C#，得到 `GameController.cs`、`LevelData.cs`、`TrackBuilder.cs` 等 13 个文件。

## 三、`GameController` 里的三层密钥

反编译后直接搜 `Flag` / `Archive` / `Echo`：

| 成员 | 作用 |
| --- | --- |
| `EchoSeed` (32B) | 硬编码种子 |
| `GetSecret()` | `secret[i] = EchoSeed[i] ^ (91 + 29*i)` |
| `FlagBlob` (35B) | 硬编码的 flag 密文 |
| `FlagPlain()` | `out[i] = FlagBlob[i] ^ secret[i % 32] ^ ((7*i + 3) & 255)`，**返回 UTF-8 明文** |
| `ComputeEcho(colors, runDigest)` | `HMACSHA256(secret, "ECHO|" + colors + "|" + runDigest)` 前 8 字节的 hex → 16 位回响码 |
| `WriteArchive(colors)` | `key = SHA256(colors + "|" + echoCode)`，`iv = SHA256(sessionNonce + "|iv")[:16]`，AES-256-CBC 加密 `FlagPlain()`，写出 `OWFLAG1\0 + echoCode + iv + ciphertext` |

注意 `ComputeResult()` 里：

```csharp
this.echoCode = GameController.ComputeEcho(text, this.RunDigest());
this.flagText = GameController.FlagPlain();   // ← 明文，与本次演奏无关
this.WriteArchive(text);                      // ← 只是把明文再加密一次
```

`FlagPlain()` 是**纯静态、无参数**的：只要拿到 `EchoSeed` 和 `FlagBlob` 就能算出 flag。回响码、颜色串、AES 只是「让玩家在通关后拿到同一串 flag」的仪式，且回响码里还用了 `sessionNonce`（每次随机）来「每次都不同」，属于典型障眼法。

## 四、静态还原

```python
EchoSeed = bytes([157,120,55,38,36,109,196,252,183,124,169,220,58,45,104,50,
                  106,75,132,87,24,121,125,224,176,41,172,89,218,209,253,232])
FlagBlob = bytes([140,89,240,216,178,220,208,130,171,1,234,38,168,203,152,15,
                  64,74,2,109,122,61,102,131,102,244,97,172,249,139,133,218,87,153,46])
secret = bytes(x ^ ((91 + i*29) & 255) for i,x in enumerate(EchoSeed))
plain  = bytes((c ^ secret[i%32] ^ ((i*7+3)&255)) & 255 for i,c in enumerate(FlagBlob))
print(plain.decode())     # ISCTF{0ld_w0rld_r3b0rn_1n_9_c0l0rs}
```

结果与题面「九段颜色」（`0ld_w0rld_r3b0rn_1n_9_c0l0rs`）呼应，`ISCTF{...}` 格式、35 字节长度、UTF-8 全部自洽。

（若想验证 AES 那层：可以从 `level.json` 取 `colors`，再用任一回响码与 `sessionNonce` 复现密钥/IV，解出的明文与上式相同——但没必要。）

## 小结

单文件 Unity + Mono 题的正确打开方式：先按 EOCD 把内嵌 ZIP 切出来，再反编译 `Assembly-CSharp.dll`。本题用「动态回响码 + 谱面颜色 + AES 档案」制造了必须通关的假象，但 `FlagPlain()` 的三个输入全是程序集里的静态常量，直接照抄算法即得 flag，259 次击打一次都不用按。
