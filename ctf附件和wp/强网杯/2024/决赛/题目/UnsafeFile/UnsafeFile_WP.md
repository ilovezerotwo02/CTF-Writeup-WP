---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: UnsafeFile
方向: Reverse
来源: https://xia0ji233.github.io/2024/12/11/qwb2024_final_reverse
抓取时间: 2026-12-13
完整度: 完整
---

# UnsafeFile（Reverse · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 Reverse 题。附件压缩包密码 `2024qwbfinal`。
样本伪装成「植物大战僵尸修改器」，实际会拉起 DBK 驱动、弹出计算器，并对目标文件做类勒索加密。
要求还原加密算法并解出被加密的文件。

## 分析

附件为伪装成「植物大战僵尸修改器」的类勒索样本：会拉起 DBK 驱动、弹出计算器，并把目标文件加密。

### 静态：从 CT 脚本解到 luac，再到 lua

`decodeFunction` 解密出一段 luac，用 `unluac_2023_12_24.jar`（<https://sourceforge.net/projects/unluac/files/Unstable/>）
还原出 lua 源码，可见脚本把 `C:\system.dll` 注入到进程里。

### 静态：dll 里的加密逻辑

`system.dll` 的 `StartAddress` 是个死循环，等 `while (!byte_1000C6DC)` 标志位置位才继续；
FindCrypt 扫到 AES（函数 `10001840` / `10001790`）。

## 利用 / 解题步骤

### 动态调试

自写一个死循环 demo 进程，把 `system.dll` 用远线程注入进去，再把 dllmain 开头 patch 成 `int 3` 断下来；
手动把 `byte_1000C6DC` 改成 1 跳过等待循环。

观察结论：

- 目标文件长度必须是 16 的倍数；
- AES 第三参数每次调用都不同（样例 `C3 67 B7 93 5E 0D AB 9A 48 3D BA EB 65 5F B5 92`），第二参数指向 `0xBAADF00D`；
- 加密后 16 字节变 48 字节 ⇒ 密钥一定存在文件里。

### 找到真密钥

`system.dll + 25C6` 处对 `0068D14D` 指向的内存做了 0x10 字节的异或，异或 key 是 `0x5A` ——
即**真密钥每字节 ^0x5A 存在倒数第二行，最后一行为 IV** ⇒ AES-CBC。

而原始 16 字节密钥 / IV 是 `initterm` 里用 `std::_Random_device` + 梅森旋转（常数 `0x6C078965`）两次生成的，
分别落在 `1000C6E0`（密钥原文）与 `1000C6EC`（IV）。

### 恢复文件

因为 lua 侧对 key 也做了 hook，解密时要**先交换高低半字节再异或**：

```c
key[i] = ((key[i] << 4) | (key[i] >> 4)) ^ 0x5A;
```

样例密文（16 字节）：

```
\xcd\x8b\x95\xe3\x1f\x16\xd9\x21\x6b\x3c\x3c\x24\xb2\x6e\x98\xe7
```

## exp / 脚本

### demo 进程（死循环，供注入）

```
#include<stdio.h>
#include<stdlib.h>
#include<windows.h>
int main(){
 while(1){
        Sleep(1000);
    }
}
```

### 解密 key 的 C 代码

```
#include<stdio.h>

int main(){
 unsigned char key[]="\xcd\x8b\x95\xe3\x1f\x16\xd9\x21\x6b\x3c\x3c\x24\xb2\x6e\x98\xe7";
 for(int i=0;i<16;i++){
 unsigned char t=key[i]&0xf;
		key[i]>>=4;
		key[i]|=t<<4;
		key[i]^=0x5A;
 printf("%02x ",key[i]);
	}
}
```

## flag

原帖未贴 flag 明文；分析链与解密代码完整。
