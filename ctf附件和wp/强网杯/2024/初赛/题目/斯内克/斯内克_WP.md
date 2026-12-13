---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: 斯内克
方向: Reverse
来源: https://github.com/CTF-Archives/2024-qwbs8, https://fanshanng.cn/p/qwbs8, https://cn-sec.com/archives/3364589.html
抓取时间: 2026-12-13
完整度: 完整
---

# 斯内克（Reverse · 强网杯 2024 初赛）

## 题面

> 我不希望我的蛇被人捡到能直接使用。

Hint: 赛题附件已更新，总体算法并未修改。对于解决此赛题，需关注以下内容：

1. 需要选手的操作序列最短

2. 赛题内设用于触发验证的轮次减少

3. 选手可忽略由蛇的身体长度引起的可能

蛇要最优走好每一步；蛇不应该直接调头(如当蛇往右走时，不能直接转变方向为左)，否则会咬伤自己。

## 分析

附件 `snake.exe`（76KB，Windows 控制台贪吃蛇）。题干提示：*我不希望我的蛇被人捡到能直接使用*；Hint 说明**操作序列最短**、触发验证的轮次可减少、忽略蛇身长度、蛇不能直接调头。

程序在**吃到第 10 分**时会把一段解密代码写到动态申请的内存里并跳过去执行（`lpAddress` = `0x000002373D8A0000`），所以先正常玩到 10 分，在调试器里断下，用 IDC 脚本把该段 dump 出来（`0x000002373D8A0000 ~ 0x000002373D8A047F`，共 0x480 字节）存成 `1.bin`，再对 `1.bin` 做静态分析。

顺带记下 Windows 虚拟键位与 ASCII 的对应（写自动玩脚本用）：`VK_LEFT 0x25 → '%'`、`VK_UP 0x26 → '&'`、`VK_RIGHT 0x27 → '\\'`、`VK_DOWN 0x28 → '('`。


恢复出的 `sub_0` 是一个 **XTEA 变体**（key 为字符串 `W31c0m3. 2 QWBs8`，`v9 = -1640531527` 即 `-delta`）：

- 前 0x20 轮对 `v11/v12` 做加密（`v11 += (k[v8&3] + v8) ^ (v12 + ((v12>>5) ^ (16*v12)))`，`v8 += v9`，再对称更新 `v12`，key 索引用 `(v8>>11)&3`）；
- 接着 0x20 轮对 `v13/v14` 同样处理；
- 最后交错异或 `v11^=v13; v12^=v14; v14^=v11; v13^=v12`；
- 与 `v17[16] = {-104,-96,-39,-104,-70,-105,27,113,-101,-127,68,47,85,-72,55,-33}` 逐字节比较。

## IDC dump 脚本

```
// 定义需要提取的起始地址和结束地址（替换为你的实际地址）
auto start_addr = 0x000002373D8A0000;
auto end_addr = 0x000002373D8A047F;
auto file_handle, byte_count, i;

// 创建/打开1.bin文件（"wb"表示二进制写入模式）
file_handle = fopen("1.bin", "wb");
if (file_handle == 0)
{
    Message("创建文件失败！请检查路径\n");
    return;
}

// 计算需要导出的字节数（结束地址 - 起始地址 + 1，确保包含最后一个字节）
byte_count = end_addr - start_addr + 1;

// 循环读取每个地址的字节并写入文件
for (i = 0; i < byte_count; i++)
{
    fputc(Byte(start_addr + i), file_handle);
}

// 关闭文件并提示成功
fclose(file_handle);
Message("导出成功！共导出 %d 字节到 1.bin\n", byte_count);
```


## dump 出来的 sub_0 反编译

```
char __fastcall sub_0(__int64 a1, __int64 a2, __int64 a3, unsigned int *a4)
{
  char *v4; // rdi
  __int64 n78; // rcx
  char v7; // [rsp+20h] [rbp+0h] BYREF
  unsigned int v8; // [rsp+24h] [rbp+4h]
  int v9; // [rsp+44h] [rbp+24h]
  _DWORD v10[12]; // [rsp+68h] [rbp+48h] BYREF
  unsigned int v11; // [rsp+98h] [rbp+78h]
  unsigned int v12; // [rsp+9Ch] [rbp+7Ch]
  unsigned int v13; // [rsp+A0h] [rbp+80h]
  unsigned int v14; // [rsp+A4h] [rbp+84h]
  unsigned int n0x20; // [rsp+C4h] [rbp+A4h]
  unsigned int n0x20_1; // [rsp+E4h] [rbp+C4h]
  _BYTE v17[44]; // [rsp+108h] [rbp+E8h]
  int n16; // [rsp+134h] [rbp+114h]

  v4 = &v7;
  for ( n78 = 78; n78; --n78 )
  {
    *(_DWORD *)v4 = -858993460;
    v4 += 4;
  }
  v8 = 0;
  v9 = -1640531527;
  qmemcpy(v10, "W31c0m3. 2 QWBs8", 16);
  v11 = *a4;
  v12 = a4[1];
  v13 = a4[2];
  v14 = a4[3];
  for ( n0x20 = 0; n0x20 < 0x20; ++n0x20 )
  {
    v11 += (v10[v8 & 3] + v8) ^ (v12 + ((v12 >> 5) ^ (16 * v12)));
    v8 += v9;
    v12 += (v10[(v8 >> 11) & 3] + v8) ^ (v11 + ((v11 >> 5) ^ (16 * v11)));
  }
  for ( n0x20_1 = 0; n0x20_1 < 0x20; ++n0x20_1 )
  {
    v13 += (v10[v8 & 3] + v8) ^ (v14 + ((v14 >> 5) ^ (16 * v14)));
    v8 += v9;
    v14 += (v10[(v8 >> 11) & 3] + v8) ^ (v13 + ((v13 >> 5) ^ (16 * v13)));
  }
  v11 ^= v13;
  v12 ^= v14;
  v14 ^= v11;
  v13 ^= v12;
  v17[0] = -104;
  v17[1] = -96;
  v17[2] = -39;
  v17[3] = -104;
  v17[4] = -70;
  v17[5] = -105;
  v17[6] = 27;
  v17[7] = 113;
  v17[8] = -101;
  v17[9] = -127;
  v17[10] = 68;
  v17[11] = 47;
  v17[12] = 85;
  v17[13] = -72;
  v17[14] = 55;
  v17[15] = -33;
  for ( n16 = 0; n16 < 16; ++n16 )
  {
    if ( *((char *)&v11 + n16) != (char)v17[n16] )
      return 0;
  }
  return 1;
}
```


## 解密脚本（Python，完整可运行）

```
from ctypes import *

delta = 0x9e3779b9
sum1 = c_uint32(delta * 64)

def decrypt(v, k):
    v0 = c_uint32(v[0])
    v1 = c_uint32(v[1])
    for i in range(32):
        # 解密轮次运算
        v1.value -= (((v0.value << 4) ^ (v0.value >> 5)) + v0.value) ^ (sum1.value + k[(sum1.value >> 11) & 3])
        sum1.value -= delta
        v0.value -= (((v1.value << 4) ^ (v1.value >> 5)) + v1.value) ^ (sum1.value + k[sum1.value & 3])
    return v0.value, v1.value

def long_to_bytes(n):
    return n.to_bytes((n.bit_length() + 7) // 8, byteorder='big') or b'\x00'

if __name__ == '__main__':
    a = [0x98D9A098, 0x711B97BA, 0x2F44819B, 0xDF37B855]
    k = [0x63313357, 0x2E336D30, 0x51203220, 0x38734257]
    
    # 预处理异或操作
    a[2] ^= a[1]
    a[3] ^= a[0]
    a[1] ^= a[3]
    a[0] ^= a[2]
    
    temp = [0] * 2
    # 分块解密
    for i in range(1, -1, -1):
        temp[0] = a[i * 2]
        temp[1] = a[i * 2 + 1]
        res = decrypt(temp, k)
        a[i * 2] = res[0]
        a[i * 2 + 1] = res[1]
    
    # 转换为字符串并输出
    for i in range(len(a)):
        # 使用自定义的long_to_bytes并处理字节顺序
        print(long_to_bytes(a[i])[::-1].decode(errors='ignore'), end='')
#flag{G0@d_Snake}
```


## 自动玩（BFS 求最短操作序列）

题干 Hint 提示「操作序列最短」「触发验证轮次减少」，所以自动玩必须走**最短路径**，否则不会在第 10 分触发那段代码。or4nge 的做法是自带一份 MD5 实现的 C++ 程序做 BFS，找满足条件的路径序列。

## flag

`flag{G0@d_Snake}`（fanshanng 题解给出，解密脚本注释中也一致）。
