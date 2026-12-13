---
赛事: 强网杯（第九届）
年份: 2025
阶段: 决赛
题目: csnote
方向: Pwn
来源: https://rocketma.dev/2025/12/11/csnote.final/, https://nese.team/awards/2025
抓取时间: 2026-12-13
完整度: 完整
---

# csnote / RW · Pwn

> **注意**：线下赛官方未公开正式题面文本。以下为据附件与公开题解（RocketDev）还原的题目信息。

## 文件属性

| 属性 | 值 |
|---|---|
| Arch | amd64 |
| RELRO | Full |
| Canary | on |
| NX | on |
| PIE | on |
| strip | yes |
| libc | Arch 2.42 |

## 结构

题目自己实现了一个堆：分配地址来自 `getrandom` 系统调用（不可预测）；分配页附近有 `PROT_NONE` 页阻止越界访问；所有分配都是非线性的，相邻的堆块不会分配到一起。

有两种 chunk：

```c
typedef struct {
    long size_flag;
    char buf[0xf8];
} small;

typedef struct {
    long size_flag;
    char *buf;
    void (*writer)(char *buf, long size);
} large;
```

- `size <= 0xf8` → `size_flag = 0x8000000000000000 | size`（负数）；
- 小块被释放后全填 `0xde`（仍是负数）；
- 大块 `size_flag = size`（正数）。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。

## 分析

### 1. 漏洞点在 edit
逆向很重（自实现堆 + 地址随机），需要 fuzz 辅助。fuzz 后发现 `edit` 里的 `read(0, chunk->buf, size)`：

- 对**大块**，`size` 取记录的 `size_flag`；
- 对**小块**，`size` **沿用上一次的值**。

例如上次 `create` 时写过 `0x90000`，之后再 edit 任意小块，`read` 仍会读 `0x90000` 字节 → 堆溢出。

### 2. 用溢出做类型转换
统计发现：前 256 个堆块虽然相邻两次分配的地址不相邻，但**总体分配在同一片区域**。因此可以爆破，用溢出覆写「下一个堆块」的 `size_flag`，把小块的负数 `size_flag` 改成正常正数 → 小块被当成大块，`buf` 字段被我们当成指针使用，从而获得任意读写。

## 利用步骤（`LOOP=24`，`SMALL = 1<<63`）

1. 建 24 个 `0x20` 小块（idx 0–23），再建 24 个 `0x100` 大块（idx 24–47）。
2. 对每个小块 `edit(i, p64(SMALL | 0x20).rjust(0x100))` —— 用溢出把下一个小块的 `size_flag` 改写。
3. 遍历大块 `reader(i)`，若返回内容 `buf[1:4] != b'\0'*3` 说明撞上了被改写的小块（碰撞成功）。
4. 泄 PIE：`pie_base = u64(buf[8:16]) - 0x1220`（`buf[8:16]` 是堆块里残留的指针）。
5. 改写该大块的 `buf` 指向 GOT：`edit(i, flat(elf.got['puts'], elf.plt['puts']))`，再 `create(3*LOOP, 0x120, b'a')` 触发 `reader`，得到 `puts` 真实地址。
6. 泄 libc：先 `edit(k, p64(0x100).rjust(0x100))` 把一个小块改回来，循环 `reader(i)` 直到 `buf[6] == 10`（puts 地址末尾换行），`libc_base = u64(buf[:6] + b'\0\0') - libc.symbols['puts']`。
7. 拿 shell：`create(256, 0x120, b'a')` 造一个大块，`edit(k, b'a'*0xf8 + flat(0x200, next(libc.search(b'/bin/sh')), libc.symbols['system'])))` —— 覆写大块的 `buf` 与 `writer` 函数指针。
8. `reader(i, False)` 触发 `writer(buf, size)` → `system("/bin/sh")`，再 `cat flag`。

## 脚本

`exp.py` 为完整可运行脚本（来源：RocketDev 公开 WP，已按原文转录）。

## flag

> 线下赛题，公开题解以 `cat flag` 交互收尾，未贴出 flag 原文（不同队伍目标 flag 不同）。

## 备注

- 原文提示：`swap` 功能里还有第二个洞，作者未细看。
- 本方案不稳定：覆写过程中可能把原本的小块改成大块，而上面填的是垃圾数据，会导致 `read` 阻塞；由于一开始没有任何指针，无法预先填好正确指针，这是方案不稳定的根因。
- 本题线下赛分值 26.44。
