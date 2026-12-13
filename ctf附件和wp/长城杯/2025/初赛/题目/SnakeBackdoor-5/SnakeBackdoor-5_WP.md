---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: SnakeBackdoor-5
方向: 流量分析
来源: aristore.top https://aristore.top/posts/CISCN2025Quals/
抓取时间: 2026-12-13
完整度: 完整
---

# SnakeBackdoor-5 流量分析 Writeup

## 题面

> 请提取驻留的木马本体文件，通过逆向分析找出木马样本通信使用的加密密钥（hex，小写字母），结果提交形式：flag{[0-9a-f]+}

## 公开题解

### 来源：aristore.top

> 原文：https://aristore.top/posts/CISCN2025Quals/

## SnakeBackdoor-5

### Challenge

> 请提取驻留的木马本体文件，通过逆向分析找出木马样本通信使用的加密密钥（hex，小写字母），结果提交形式：flag{[0-9a-f]+}

### Solution

吃了不会逆向的亏，这一问没做出来连带着下一问也做不出来

先用 DIE 查壳

![CISCN2025Quals-5](https://aristore.top/images/loading.svg)

没有壳，是个 ELF 程序

分析木马的主入口点

![CISCN2025Quals-6](https://aristore.top/images/loading.svg)

这是一个加密的反弹 shell，C2 地址是 `192.168.1.201:58782`，协议是 TCP

![CISCN2025Quals-7](https://aristore.top/images/loading.svg)

`sub_18ED` 的作用是使用 TCP socket 接收函数（`recv`）循环读取数据

程序没有硬编码加密密钥，而是采用了一种基于 PRNG 的动态密钥生成方案

这里的 `command_` 是网络字节序，因此在获取 `command_` 后要对其转换字节序，将主机字节序的结果存入 `seed`：`seed = (command_ >> 8) & 0xFF00 | (command_ << 8) & 0xFF0000 | (command_ << 24) | HIBYTE(command_);`

用 seed 初始化随机数生成器后连续调用4次 `rand()`，生成了 4 个 32 位整数然后把它们存在数组 `v8` 里

根据前面逆向的结果回到流量数据包寻找那个四字节的种子，构造以下规则筛选符合要求的流量（来自 `192.168.1.201:58782` 的长度为 4 字节的 TCP 流量）

text

```
1(ip.src == 192.168.1.201 && tcp.port == 58782) && tcp.len == 4
```

![CISCN2025Quals-8](https://aristore.top/images/loading.svg)

第一条结果就是程序接收到的种子 `34952046`

拿到种子后就可以还原加密密钥了

前面第 40 行的代码之所以需要转换字节序是因为它通过 Socket 接收到的是大端序的原始字节流，直接被小端序架构的 CPU 读取时会发生内存解释错误，因此需要将字节序调整为 CPU 能正确理解的主机序；人工提取直接把数据的逻辑数值作为整型常量定义即可，编译器在编译时会自动处理该数值在当前架构下的内存布局（也就是自动存为小端序）。

c

```
1#include <stdio.h>2#include <stdlib.h>3#define HIBYTE(x) (((x) >> 24) & 0xFF)4 5int main() {6    unsigned int seed = 0x34952046;7 8    srand(seed);9 10    for (int i = 0; i <= 3; i++) {11        unsigned int r = rand();12        unsigned char *ptr = (unsigned char *)&r;13        for (int j = 0; j < 4; j++) {14            printf("%02x", ptr[j]);15        }16    }17 18    return 0;19}
```

Windows 的 `rand()` 和 Linux 的实现不同，木马是在 Linux 编译的所以这里在 kali 编译运行

![CISCN2025Quals-9](https://aristore.top/images/loading.svg)

得到加密密钥 `ac46fb610b313b4f32fc642d8834b456`

### FLAG

flag

```
🚩flag{ac46fb610b313b4f32fc642d8834b456}
```

