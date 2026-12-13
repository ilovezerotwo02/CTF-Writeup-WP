# ISCTF 2026 — Crypto「MioCrypt 2.0」Writeup

## Flag

```
ISCTF{Kept_1t_S4fe_4_You,Nya~Zako!}
```

## 附件

- `MioCrypt2.0.exe`：Windows x64「勒索」程序（MSVC 编译，带 pdb 路径）
- `flag`：8,389,961 字节，以 `MIOCRYPT2` 开头

**全程只做静态分析，没有运行 exe。**

## 1. 字符串里的诱饵

UTF-16 字符串里有一段 base64，解开是「勒索信」，其中 `Flag : ISCTF{nice_try_but_no}`，还有 `Hint : 1MioChanIsAlwaysRight0000Zako`。都是干扰项。

## 2. 逆向加密流程

导入表只有 bcrypt.dll 的 CNG 接口。用 `llvm-objdump -d` 反汇编，按 BCrypt thunk 的调用点定位到三个函数：

| 地址 | 作用 |
|---|---|
| `0x140001a40` | 生成 32 字节密钥：4 次 `rdrand`，失败回落到 `BCryptGenRandom` |
| `0x140001be0` | `BCryptOpenAlgorithmProvider(L"RSA")` + `BCryptImportKeyPair(L"RSAPUBLICBLOB")`，**RSA-2048 OAEP(SHA256)** 加密 AES 密钥，输出 256 字节 |
| `0x140001e30` | `BCryptOpenAlgorithmProvider(L"AES")`，`BCryptSetProperty(L"ChainingMode", L"ChainingModeECB")`，32 字节密钥，**AES-256-ECB**、无填充（要求长度是 16 的倍数） |

主流程 `0x1400021a0` 拼接输出文件：

```
"MIOCRYPT2" (9 B) || RSA-OAEP(key) (256 B) || AES-256-ECB(原文件)
```

RSA-2048 + OAEP + 随机密钥，正面解不开。突破口在 **ECB**：相同明文块 → 相同密文块。

## 3. ECB 企鹅

从偏移 265 开始按 16 字节切块：

- 共 524,356 块，只有 **1669 种不同的块**；
- 最常见的一个块出现 506,926 次（≈ 97%）→ 大面积纯色背景。

典型的图片被 ECB 加密。计算块序列的自相关，周期为 **256 块 = 4096 字节/行**。

再看大小：`524,356 × 16 = 8,389,696`；`4096 × 2048 = 8,388,608`；多出 1088 字节 ≈ BMP 文件头 54 + 256 色调色板 1024 = 1078 字节（加上补齐到 16 字节）。所以原文件是 **8 位调色板 BMP，4096 × 2048**，每块对应 16 个像素。

（一开始误按 32 bpp 渲染成 1024 宽，文字被横向压扁成 1/4，看不清；改成 8 bpp 的 4096 宽后就正常了。）

渲染规则：背景块 → 白色，其他块 → 黑色；BMP 行序自下而上，所以要上下翻转。

## 解题脚本

```python
import numpy as np
from PIL import Image

d = open("flag", "rb").read()[9 + 256:]
blocks = [d[i:i+16] for i in range(0, len(d), 16)]
ids = {}
S = np.array([ids.setdefault(b, len(ids)) for b in blocks])
bg = np.bincount(S).argmax()

a = S[67:67 + 256*2048].reshape(-1, 256)[::-1]        # 跳过 BMP 头，行序翻转
img = np.where(a == bg, 255, 0).astype(np.uint8)
im = Image.fromarray(img).resize((4096, 2048), Image.NEAREST)   # 1 块 = 16 px
im = im.crop(Image.eval(im, lambda v: 255 - v).getbbox())
im = im.rotate(27, expand=True, fillcolor=255, resample=Image.BICUBIC)  # 文字是斜的，转正
im.save("flag.png")
```

图中文字：

```
ISCTF{Kept_1t_S4fe_4_You,Nya~Zako!}
```

（逐字放大核对过：`1t` 是数字 1，和 `ISCTF` 里带双侧衬线的 I 字形不同；`S4fe` 和 `_4_` 都是数字 4；是 `Nya` 不是 `Mya`。）

## 要点

- 不管外层 RSA 多强，ECB 都会泄露明文结构；图片（尤其是大面积纯色的位图）几乎能直接「看」出来；
- 确定图片宽度：块序列自相关找周期；确定位深：用文件头大小和总长度反推。
