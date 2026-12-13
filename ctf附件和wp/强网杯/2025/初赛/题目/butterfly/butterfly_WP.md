---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: butterfly
方向: Reverse
来源: https://raw.githubusercontent.com/jiegec/ctf-writeups/master/docs/2025-10-18-qiangwangbei-quals-2025/butterfly.md, https://cn-sec.com/archives/4597169.html, https://cn-sec.com/archives/4597026.html, https://blog.xmcve.com/2025/10/20/强网杯S9-Polaris战队Writeup/
抓取时间: 2026-12-13
完整度: 完整
---

# butterfly / Reverse

## 题面
无题面，直接给二进制与 36 字节密文 + 32 字节 key 文件。

## 分析

### 1. 反编译核心代码
`main` 是典型的 **x86 MMX 指令**（`_m_pxor` / `_m_psrlwi` / `_m_psllqi` / `_m_paddb`），按 8 字节一块处理：

```c
v23[0] = _mm_loadu_si128((const __m128i *)"MMXEncode2024");   // 16 字节常量 "MMXEncode2024"
v24[0] = *(__m64 *)&v23[0];                                    // 只取前 8 字节
if ((int)size > 7) {
    do {
        v18 = _m_pxor((__m64)v17->m64_u64, v24[0]);                        // x = block ^ key8
        v19 = _m_por(_m_psrlwi(v18, 8u), _m_psllwi(v18, 8u));              // y = 16 位字内高低字节交换
        v17->m64_u64 = _m_paddb(
            _m_por(_m_psllqi(v19, 1u), _m_psrlqi(v19, 0x3Fu)),             // z = rol64(y, 1)
            v24[0]);                                                       // out = z + key8（逐字节）
        if (&v13[(unsigned int)(size - 1) >> 3] == v17) break;
        ++v17;
    } while (&v13[((unsigned int)(size - 8) >> 3) + 1] != v17);
}
```

即每 8 字节块：
1. `x = block XOR key8`
2. `y = swap_bytes_in_16bit_words(x)`（每 2 字节内高低互换）
3. `z = rol64(y, 1)`
4. `out = z + key8`（**逐字节 mod 256 相加**，`_m_paddb` 是 8 个独立字节加）

`key8` 就是常量 `"MMXEncode2024"` 的前 8 字节 —— 与附件里 `encode.dat.key`（32 字节，内容 `MMXEncode2024\0` + `Encoding file: %s\n`）的前 8 字节一致，可反向确认。

### 2. 逆运算
按逆序拆：`sub key8` → `ror64(.., 1)` → `swap_bytes_in_16bit_words` → `xor key8`。

jiegec 直接用 MMX intrinsics 写逆向：

```c
__m64 step1 = _m_psubb(encrypted, key);                        // 逆 paddb
__m64 step2 = _m_por(_m_psrlqi(step1, 1u), _m_psllqi(step1, 0x3Fu));  // 逆 rol64(,1)
__m64 step3 = _m_por(_m_psllwi(step2, 8u), _m_psrlwi(step2, 8u));     // 逆 16 位字节交换
__m64 decrypted = _m_pxor(step3, key);                         // 逆 xor
```

Ginkgo 用纯 Python（等价、不需要 MMX）：

```python
def decrypt_block(block, key):
    d = struct.unpack('<Q', block)[0]
    k = struct.unpack('<Q', key)[0]
    res = 0
    for i in range(8):                      # 逆 paddb：逐字节减
        b  = (d >> 8*i) & 0xFF
        kb = (k >> 8*i) & 0xFF
        res |= ((b - kb) & 0xFF) << 8*i
    res = (res >> 1) | ((res & 1) << 63)    # 逆 rol64(,1) = ror64(,1)
    swp = 0
    for i in (0, 16, 32, 48):               # 逆 16 位字内字节交换
        w = (res >> i) & 0xFFFF
        swp |= (((w & 0xFF) << 8) | (w >> 8)) << i
    return struct.pack('<Q', swp ^ k)
```

注意逐字节减要用 `& 0xFF` 保持 8 位独立（不能当成 64 位减法）。

### 3. 验证（本机实测）

用附件直接跑 `decode_mmx.py`：

```
$ python decode_mmx.py encode.dat
b'flag{butter_fly_mmx_encode_7778167}\n'
```

**关键细节：原程序的循环上界是 `(size-1)>>3`，即只编码完整 8 字节块，尾部不足 8 字节的部分保持原文、不参与任何运算。**

附件是 36 字节 → 只编码前 4 块（32 字节），最后 4 字节 `67}\n` 是明文尾巴，直接拼回去即可。若把尾巴 pad 成 8 字节也参与运算，会得到错误结果（这正是网上出现 `777819`、`77781` 等不同写法的原因）。

## 脚本
`decode_mmx.py`（纯 Python，免编译，正确处理尾部）。

## flag
```
flag{butter_fly_mmx_encode_7778167}
```

## 备注
- jiegec（Redbud）与 W&M 的结果均为 `flag{butter_fly_mmx_encode_7778167}`，**与本机对附件实测一致**；Polaris 文中写作 `777819`，与附件实际数据不符（应为记录笔误）；Ginkgo 未贴明文。
- `encode.dat` 只有 36 字节，`rol64` 与字节交换都按 8 字节块操作，尾部必须原样保留。
