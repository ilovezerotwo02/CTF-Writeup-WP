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
