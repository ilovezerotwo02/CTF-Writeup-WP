---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: solve2-apk
方向: Reverse
来源: https://github.com/CTF-Archives/2024-qwbs8, https://aar0n3906.github.io/2024/11/28/强网杯2024部分re
抓取时间: 2026-12-13
完整度: 完整
---

# solve2-apk（Reverse · 强网杯 2024 初赛）

## 题面

> 官方题面仅登记题目名与附件，未提供文字描述（README 原文为 None）。

## 分析

附件是 `app-release.apk`（1.2MB）。用 **JEB** 打开，全局搜关键词 `success` 定位到校验逻辑，链路分两层：

1. **外层是魔改 TEA**：先过前 32 字节的检测，才能进入下一层判断。TEA 是对称分组密码，反编译的常量 `k[4] = {598323648, 1213115916, 970832168, 274853062}`、`sum = 0xC6EF3720`、`delta = 0x9e3779b9`、32 轮，还有一处 `switchEndian` 处理大小端。

2. **内层是 Twofish**：进入 `H0.a.successWithString()` 后可见两个 `[256]` 的 S 盒，搜其中部分数据可确认是 Twofish；按源码对位置在 `H0.a.c` 下断点动调取 key，再对 `v2[15]` 下断点取两段 `data[16]`。

3. 输入前半段 flag 再跑一次 check，会回显 `Come on you are about to get it` 与 `flag{iT3N0t7H@tH111111111111111}`；part2 用的是 **RC4**，把提取到的加密值按 RC4 解回、再异或 `data2[16]` 即得第二段。

## 反编译片段 / TEA 实现

```
#include <iostream>
#include <cstdio>
#include <stdint.h>  // For uint32_t
using namespace std;

void tea_decrypt(uint32_t* v) {
    uint32_t v0 = v[0], v1 = v[1], sum = 0xC6EF3720, i; 
    uint32_t delta = 0x9e3779b9;
    uint32_t k[5] = { 598323648, 1213115916, 970832168, 274853062};
    
    for (i = 0; i < 32; i++) {

        v1 -= (((v0 << 4) + k[2] ^ v0) + (sum ^ (v0 >> 5)) + k[3]);
        v0 -= (((v1 << 4) + k[0] ^ v1) + (sum ^ (v1 >> 5)) + k[1]);
		sum -= delta;
    }
    v[0] = v0;
    v[1] = v1;
}

uint32_t switchEndian(uint32_t num) {
    return ((num >> 24) & 0x000000FF) | // 取最高字节
           ((num >> 8) & 0x0000FF00) | // 取第二字节
           ((num << 8) & 0x00FF0000) | // 取第三字节
           ((num << 24) & 0xFF000000); // 取最低字节
}

int main() {
    uint32_t key[] = { 598323648, 1213115916, 970832168, 274853062 };

    uint32_t data[] = {
        0x5E5440B0, 2057046228, 0x4A1ED228, 0x233FE7C, 0x96461450, 0x88A670ED, 0xF79BFC89, 0x20C3D75F,0
    };

    for (int i = 0; i < 8; i += 2) {
        tea_decrypt(&data[i]);
    }
    
    for (int i = 0; i < 8; ++i) {
         data[i] = switchEndian(data[i]);
    }
	printf("%s",data);
    
    return 0;
}
// Come on you are about to get it>
```


## Twofish 与数据

```
import twofish

key = bytes.fromhex("000102030405060708090a0b0c0d0e0f")  # key
tf = twofish.Twofish(key)
data1 = bytes([159, 46, 128, 211, 56, 34, 22, 223, 236, 150, 252, 143, 26, 34, 136, 115])
decrypted1 = tf.decrypt(data1)
print(decrypted1)
#flag{iT3N0t7H@tH
```


```
data2 = [169, 217, 118, 189, 119, 187, 86, 154, 49, 179, 222, 168, 101, 142, 26, 50]
enc1 = bytes([0xD8, 0xAD, 0x71, 0xC8, 0x76, 0xD3, 0x28, 0xFD, 0x37, 0xEA, 0xA6, 0xF7, 0x3F, 0xEC, 0x1B, 0x32])
enc2 = b'111111111111111}'
dec2 = ''.join(chr(data2[i] ^ enc1[i] ^ enc2[i]) for i in range(len(data2)))
print(dec2)
#@E6D0YOV7hInkS0}
```

## 完整还原脚本（TEA + switchEndian）

```
/**
    * Use (12, 8) Reed-Solomon code over GF(256) to produce a key S-box
    * 32-bit entity from two key material 32-bit entities.
    *
    * @param  k0  1st 32-bit entity.
    * @param  k1  2nd 32-bit entity.
    * @return  Remainder polynomial generated using RS code
    */
   private static final int RS_MDS_Encode( int k0, int k1) {
      int r = k1;
      for (int i = 0; i < 4; i++) // shift 1 byte at a time
         r = RS_rem( r );
      r ^= k0;
      for (int i = 0; i < 4; i++)
         r = RS_rem( r );
      return r;
   }
```


## flag

`flag{iT3N0t7H@tH111111111111111}`（长度 27，题解中原样给出）。
