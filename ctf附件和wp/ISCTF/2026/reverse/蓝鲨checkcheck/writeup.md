# ISCTF 2026 — Reverse「蓝鲨checkcheck」Writeup

## Flag

```
ISCTF{blue_shark_jni_6f2a}
```

## 附件与工具

- `蓝鲨checkcheck.zip` → `蓝鲨checkcheck.apk`（38 MB）：Flutter 应用 + `lib/{arm64-v8a,x86_64}/libblueshark_check.so`（约 180 KB，**UPX 加壳**）+ `libapp.so`（Dart AOT 快照）
- 工具：jadx（Java 层）、`readelf` / `llvm-objdump` / capstone、**UPX 4.2.4**（`upx -d`）、Python
- 交付文件：同目录 `writeup.md`、`solve.py`、`checkcheck_unpacked.so`（脱壳产物，供脚本校验）
- 复现：`python solve.py`（脚本内置 `.rodata` 表；若存在脱壳 so 会重新读表校验）

## 一、Java 层：只是个传参壳

`MainActivity` 继承 Flutter Activity，静态块 `System.loadLibrary("blueshark_check")`，只注册一个 MethodChannel 回调：

```java
if (!((String) args.d).equals("check")) { result.b(); return; }
byte[] bytes    = (byte[]) args.x("bytes");
Integer roundKey = (Integer) args.x("roundKey");
Integer salt     = (Integer) args.x("salt");
result.d(nativeCheck(bytes, roundKey, salt));
```

所以 Dart 侧把输入编码成 `bytes`，连同两个整型常量 `roundKey` / `salt` 一起丢给 native。真正的校验全在 so 里。Dart AOT 快照（`libapp.so`）里只有 UI 文案（`ISCTF{...}` 输入框占位符、`LOCAL AUTH CONSOLE`、`LIDS` 等），没有 flag 明文。

## 二、识别并脱掉 UPX 壳

直接看 `lib/x86_64/libblueshark_check.so` 会发现三处异常：

1. **section header 与 program header 对不上**：`.text` 声称在 `0x172d0..0x27da6`，但第一个 `LOAD` 只映射 `0..0x22ddc`；`dynsym` 里 `\__cxa_*` 之类的函数地址落在未映射空洞里；
2. 文件里出现 **3 处 `UPX!` 魔数**（`0x172d4`、`0x2745a`、`0x2c8b0`），`0x172f8` 还有一个只有前 8 字节正确、其余全乱码的「假 ELF 头」；
3. `DT_INIT = 0x222a0`（同时是 entry point），反汇编是一段手写 syscall 存根：`mmap/mprotect` + `add ebx,ebx / adc ebx,ebx` 位读取器 + `rep movsb`，即 UPX 风格的 NRV2B 自解压 stub；`0x22484` 处的头是 `0x0c67 / 0x08af`（栈缓冲大小 / 压缩数据长度）。

用官方 UPX 一键脱壳即可，不需要手工还原 NRV2B：

```bash
upx -t libblueshark_check.so      # [OK] linux/amd64
upx -d -f libblueshark_check.so   # 182484 -> 340264 bytes
```

脱壳后 `UPX!` 消失，`.symtab`/`.strtab` 完整（1165 个符号，564 个函数），`nativeCheck` 定位到 `0x17340`，大小 263 字节。

## 三、`nativeCheck` 的算法

JNI 参数：`rdi=JNIEnv*`、`rdx=jbyteArray bytes`、`ecx=roundKey`、`r8d=salt`。

```asm
1736e: cmp eax, 0x1a        ; GetArrayLength(bytes) 必须 == 26
17377: mov edi, 0x1a        ; new 26 字节缓冲并清零
1739e: call [rax+0x640]     ; GetByteArrayRegion(env, bytes, 0, 26, buf)
173b3: ...                  ; ExceptionCheck

173d0: 循环 i = 0 .. 25
  ecx = i / 5 (魔数 0xcccccccccccccccd)  → eax = i % 5；inc al → r = (i%5)+1
  cl  = (8*i) & 0x18                    → shift = 8*(i%4)
  edx = salt >> shift
  edx ^= roundKey + 17*i                （ebx 每轮 +0x11）
  dl  ^= buf[i]
  rol dl, cl                             （8 位循环左移 r 位）
  dl  ^= [0xe350 + i]                   （.rodata 里的 26 字节常量表）
  r9b |= dl                             逐字节 OR 累积
1740e: test r9b,r9b ; sete → 全零才返回 true
```

即对每个 `i`：

```
r     = (i % 5) + 1
shift = 8 * (i % 4)
x     = ( buf[i] ^ ((salt >> shift) & 0xff) ^ ((roundKey + 17*i) & 0xff) ) & 0xff
要求  rol8(x, r) == TABLE[i]
```

其中 `TABLE = rodata[0xe350..0xe36a]`：

```
a6 c1 d0 e3 02 39 ff 16 7e db 7d 06 32 e1 ea ba d4 ca 70 62 f3 07 5e c8 70 ed
```

`bytes` 长度 26 恰好等于 `ISCTF{` + 19 + `}`，说明传给 native 的就是 flag 的 UTF-8 字节。

## 四、不知道 `roundKey` / `salt` 也能反推

逆运算：

```
buf[i] = rol8(TABLE[i], 8-r) ^ ((salt >> shift) & 0xff) ^ ((roundKey + 17*i) & 0xff)
```

未知量只有 5 个字节：`roundKey` 的低字节（高字节不参与 `dl` 异或）和 `salt` 的 4 个字节。用 flag 前缀 `ISCTF{` 作约束：

1. 枚举 `roundKey` 低字节 `k ∈ [0,256)`；
2. 用 `i=0..3` 的已知明文反解出 `salt` 的 4 个字节（每个 `i%4` 对应一个字节）；
3. 用 `i=4,5` 交叉验证必须得到 `'F'`、`'{'`，并要求 26 字节全部为可打印 ASCII。

只有两组 `(k, salt)` 通过，且**都给出同一个 26 字节串**（两组解在 8 位异或里等价，高字节差异互相抵消）：

```
roundKey 低字节 0x37 / salt 0x00006b2d
roundKey 低字节 0xb7 / salt 0x8080ebad
→ ISCTF{blue_shark_jni_6f2a}
```

第二组只是把 `k` 与 `salt` 的高两字节各加了 `0x80`，在 `dl` 层面完全等价，因此 flag 唯一。

## 五、验证

- 长度 26 = `cmp eax,0x1a`；
- 格式 `ISCTF{...}`、内部 19 字符 `blue_shark_jni_6f2a`（与「蓝鲨 / JNI」主题吻合）；
- 把该串按上面的正向公式代回，26 次 `rol8(x,r) ^ TABLE[i]` 全为 0，`r9b` 保持 0，`nativeCheck` 返回 `true`；
- `solve.py` 从 `checkcheck_unpacked.so` 重新读取 `.rodata:0xe350` 与内置表比对一致后输出 flag。

## 小结

这题的「多层校验」是 Flutter(Dart) → JNI(Java) → UPX 加壳 native：Dart 侧只负责把输入变成字节并传两个整型常量，Java 侧只是一个 MethodChannel 转发，真正的判定在 `nativeCheck` 里。关键是**先认出 UPX 壳**（`UPX!` 魔数 + 伪造的 section header + syscall 自解压 stub），用 `upx -d` 拿到带完整符号表的 so；之后 263 字节的校验函数一目了然。即使不知道 Dart 传的 `roundKey/salt`，也能借 `ISCTF{` 前缀 + 可打印性约束把它们一起反解出来。
