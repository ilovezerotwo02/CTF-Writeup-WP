# ISCTF 2026 — Reverse「蓝鲨checker」Writeup

## Flag

```
ISCTF{C0NGr@duIat1on4_u_F1nd_tH4_f1Ag_fR0m_Th3_n@t1ve}
```

（长度 54 = `ISCTF{` 6 + 23 + 24 + `}` 1）

## 附件与环境

- `attachment.apk`：Kotlin/Java 外壳 + `lib/{arm64-v8a,armeabi-v7a,x86,x86_64}/libflagChecker.so`
- 工具：jadx 1.5.1、`llvm-objdump`（x86_64 so）、Python 3
- 复现脚本：同目录 `solve.py`，用法 `python solve.py attachment.apk`

## 一、Java 层

`MainActivity.handleFlag()` 用 `switch (c ^ 48879)` 做了状态机混淆，实际约束只有：非空、以 `ISCTF{` 开头、`}` 结尾、长度 **54**，然后 `nativeCheck(str) == 1`。

`onCreate` 里还有三层反调试/完整性检查，静态分析可全部绕过、无需运行：

- `SignatureVerifier.verifyOrExit()`：校验签名 SHA-256 指纹 `C0:EA:2C:...:A5`，不符就 `System.exit(-1)`
- `DebugChecker.check_debuggable()`：`Debug.isDebuggerConnected()` / `ApplicationInfo.FLAG_DEBUGGABLE`
- native 层 0xc50：读 `/proc/self/status` 与 `/proc/thread-self/status` 的 `TracerPid`，>0 就 `_exit(-1)`

`libflagChecker.so` 的动态符号表只有 `JNI_OnLoad`（0xda0），它在 0x56c0 的 `JNINativeMethod` 表里把 `nativeCheck (Ljava/lang/String;)I` 注册到 0xe50。所以**真正逻辑在没有导出名的 0xe50**。

## 二、flag 被拆成两段，分别校验

`nativeCheck`（0xe50）用 `GetStringUTFChars` 拿到字符串后：

### 第一段：`input[6:29]`（23 字节）→ 标准 Base64 比对

0xec9 起把 `input[6:28]` 复制到 24 字节缓冲区（末位置 0），调 0xae0 的 base64 编码器（字母表 `.rodata:0x840` = 标准 `A-Za-z0-9+/`），与 `0x8de` 的字符串比较：

```
QzBOR3JAZHVJYXQxb240X3VfRjFuZF8=
```

解码即得：

```
C0NGr@duIat1on4_u_F1nd_
```

（这就是 flag 的第 7~29 字节。）

### 第二段：`input[29:53]`（24 字节）→ XXTEA 变体 + Base64 比对

0xf4b 起把 `input[29:52]` 复制到 25 字节缓冲区，然后：

- `__strlen_chk` 得长度 24，PKCS#7 补 `0x08` × 8 → 32 字节，分 2 个 16 字节块；
- 密钥：第一段前 16 字节 `C0NGr@duIat1on4_` 按 LE 拆成 4 个 u32：`0x474e3043, 0x75644072, 0x31746149, 0x5f346e6f`；
- IV：第一段 **base64 字符串**的前 16 字节 `QzBOR3JAZHVJYXQx`；后续块的 IV 是上一块的密文（0x13c2 把 `rbx` 更新为 `out + i`），即 CBC 式链接；
- 每个 16 字节块先与 IV 逐字节异或，按 LE 拆成 `v[0..3]`，跑 **19 轮** 4 字 XXTEA 变体（`6 + 52/4 = 19`），`delta = 0x9E3779B9`，`sum` 从第 1 轮的 `1*delta` 开始逐轮累加：

```python
for r in range(1, 20):
    s = (r * DELTA) & 0xffffffff
    e = (s >> 2) & 3
    for i in range(4):
        y, z = v[(i+1)&3], v[(i-1)&3]        # 用本轮已更新的值
        mx = (((z >> 5) ^ (y << 2)) + ((y >> 3) ^ (z << 4))) & M
        v[i] = (v[i] + (mx ^ (((s ^ y) + (key[(e ^ i) & 3] ^ z)) & M))) & M
```

> 0x10f1~0x11f3 那一大段 `pshufb / punpcklbw / pmovzxbd` 只是编译器把「16 字节异或后按 LE 打成 4 个 dword」向量化了；逐位核对各 shuffle 掩码后，等价于 `v[c] = u32(plain16[4c:4c+4] ^ IV[4c:4c+4])`，是恒等置换，没有额外置乱。

- 两块密文拼成 32 字节再做 Base64，与 `0x930` 比较：

```
g6rwR13VlbI84/yzhAr/0VQSlcoMSupR9rgYMr5zMtY=
```

## 三、逆向解密

`g6rw...` 解码得到 32 字节密文：

```
83aaf0475dd595b23ce3fcb3840affd15
41295ca0c4aea51f6b81832be7332d6
```

逐块逆 19 轮（从 `sum = 19*delta` 递减到 `1*delta`，每轮按 `i = 3,2,1,0` 反序减去轮函数，因为 `y/z` 取的是「该步之后」的寄存器值），再异或对应 IV：

| 块 | IV | 解密结果 |
| --- | --- | --- |
| 0 | `QzBOR3JAZHVJYXQx` | `tH4_f1Ag_fR0m_Th` |
| 1 | 块 0 的 16 字节密文 | `3_n@t1ve` + `\x08`×8 |

拼接得 `tH4_f1Ag_fR0m_Th3_n@t1ve`（24 字节），尾部 8 个 `0x08` 正好是 PKCS#7 填充，交叉验证了算法还原正确。

最终：

```
ISCTF{  C0NGr@duIat1on4_u_F1nd_  tH4_f1Ag_fR0m_Th3_n@t1ve  }
```

## 四、复现脚本要点（完整版见 `solve.py`）

```python
so = zipfile.ZipFile(apk).read('lib/x86_64/libflagChecker.so')
b64_first  = so[0x8de:0x8de+32]   # 第一段的目标 base64
b64_target = so[0x930:0x930+44]   # 第二段密文的目标 base64
first = base64.b64decode(b64_first)
iv    = b64_first[:16]
key   = struct.unpack('<4I', first[:16])
ct    = base64.b64decode(b64_target)
# 19 轮逆变换 + CBC 式异或 → 'tH4_f1Ag_fR0m_Th3_n@t1ve' + 0x08*8
```

## 小结

Java 层只是 54 字节格式检查 + 三重反调试；核心在 `RegisterNatives` 隐藏的 native 函数里：flag 前 23 字节用 Base64 直接暴露，后 24 字节用「第一段作 key、第一段 base64 作 IV」的 CBC + 4 字 XXTEA 变体加密，密文也以 Base64 常量存在 `.rodata`。两段分别逆回去再拼接即可，无需运行 APK。
