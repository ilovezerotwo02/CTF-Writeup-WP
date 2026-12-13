# 海报泄露 — WP

**Flag：`ISCTF{p0st3r_LSB_1END_z1p_w1th_pr3t3nd_p4ss}`**

## 1. 找出那张"不一样"的海报

```bash
md5sum *.png
# cover / poster_01..07 完全相同
# poster_09 单独一个 md5
# poster_10 体积 2.6M，明显偏大
```

逐个检查 IEND 之后是否有附加数据：

```python
d = open(f,'rb').read()
i = d.rfind(b'IEND') + 8
print(f, len(d) - i)     # 只有 poster_10 多出 16912 字节
```

## 2. poster_10：IEND 后面藏了一个 zip

多出来的 16912 字节 = 一段 base64 文本 + 一个 zip（`flag.png`）。

base64 头部解出来是作者留的提示：

```
#!/usr/bin/env cat
# 平台组彩蛋：往 locked.zip 里塞东西前，先把钥匙海报的 LSB 拿出来。
# 钥匙海报 = 备注里有 KEY 的那张。
```

## 3. 找"钥匙海报"：PNG 文本块

扫所有 PNG 的 tEXt/iTXt/zTXt：

```
poster_09.png  tEXt  'Comment\x00KEY: steg check me - 1bit, red channel'
```

## 4. poster_09 红通道 LSB

```python
from PIL import Image
import numpy as np
a = np.array(Image.open('poster_09.png').convert('RGBA'))
bits = (a[:,:,0] & 1).flatten()
print(np.packbits(bits).tobytes()[:160])
```

得到（前 4 字节是长度前缀 `\x00\x00\x00w`）：

```
fake_zip_do_not_bruteforce
the zip is PRETEND-encrypted:
flip the general purpose bit flag back to 0 and just extract.
```

对应题面那句"**解压需要密码的时候，先想想密码到底存不存在**"——根本没有密码。

## 5. 清伪加密位，取 flag.png

```python
import struct, zipfile
d = open('extra.bin','rb').read()
data = bytearray(d[d.find(b'PK\x03\x04'):])
for sig, off in ((b'PK\x03\x04',6), (b'PK\x01\x02',8)):
    p = 0
    while True:
        p = data.find(sig, p)
        if p < 0: break
        f = struct.unpack_from('<H', data, p+off)[0]
        struct.pack_into('<H', data, p+off, f & ~1)
        p += 4
open('fixed.zip','wb').write(data)
zipfile.ZipFile('fixed.zip').extract('flag.png')
```

`flag.png` 上直接写着：

```
Congratulations!
ISCTF{p0st3r_LSB_1END_z1p_w1th_pr3t3nd_p4ss}
```

## 小结

三层：**IEND 后附加 zip** → **另一张图的 tEXt 指路** → **红通道 1-bit LSB 说明是伪加密**。
notice.txt 里"钥匙藏在另一张海报里"是真的，但那把"钥匙"是一句说明，不是密码。
