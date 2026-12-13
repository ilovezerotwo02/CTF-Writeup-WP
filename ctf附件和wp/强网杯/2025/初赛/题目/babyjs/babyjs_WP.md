---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: babyjs
方向: Pwn
来源: https://github.com/CTF-Archives/2025-qwbs9-quals, https://nazrin.blog/2025/10/21/qwb-2025-pwn/
抓取时间: 2026-12-13
完整度: 摘要
---

# babyjs / Pwn

## 题面
> 小明在中秋夜让AI为某个js引擎添加了一个小功能，但是这个功能好像有点问题，你能找到吗？

## 分析（NázrinKacsa）

### 1. 定位被 AI 添加的功能
`qjs` 是 **QuickJS** 改版。bindiff（与官方 QuickJS 对比）发现新增了 `ArrayBuffer` / `DataView` 相关函数，其中关键的是：

- `js_array_buffer_transfer` @ `0xa6450`
- 对照正确实现 `js_array_buffer_resize` @ `0x4b370`（内部在 `0x4b424` 遍历 `abuf->array_list` 更新所有 TypedArray 视图）

### 2. 漏洞
`js_array_buffer_transfer` 在 `0xa659b` 处只做了：

```c
v13->detached    = 1;    // +8
v13->data        = 0;    // +16
v13->byte_length = 0;    // +0
```

然后直接 `js_array_buffer_constructor3(...)` 返回新 buffer，**没有遍历 `abuf->array_list` 把旧的 TypedArray 视图 detach 掉**。

作者在文末**自己加了修正**：
- `ab1.transfer()` 不带参数时不会 realloc，只是把 `data` 交给新 buffer、把旧 buffer 标记 detached，**并没有 detach 旧的 views**；
- 因此严格说是 **aliasing（视图不同步）**，不是立即的 UAF；
- 真正的 UAF 要等那块 buffer 被释放、chunk 进了 tcache/unsorted，而旧 TypedArray 仍持有 `data` 指针（exp 里 `ab1_f = null; ta1_f = null;` 之后）。

### 3. 结构体偏移（QuickJS 内部）
```c
struct JSArrayBuffer {
    int  byte_length;      // +0
    int  max_byte_length;  // +4
    uint8 detached;        // +8
    uint8 shared;          // +9
    uint8 *data;           // +16
    list_head array_list;  // +24
    void *opaque;          // +40
    free_func;             // +48
};
struct JSTypedArray {
    list_head link;        // +0
    JSObject *obj;         // +16
    JSObject *buffer;      // +24
    uint32 offset;         // +32
    uint32 length;         // +36
};
```

### 4. 利用
1. 先造 UAF 读：堆上残留 libc / 堆指针（通过构造 unsorted + tcache bin）；
2. tcache 投毒 → 任意写；
3. **但**：堆块申请后会被清零，导致「无法任意读」且清掉重要数据会 crash；
4. 改用：取堆上一个固定偏移的**函数指针** `js_parseFloat` 劫持——执行到该函数时 `rdi` 可控；
5. 把 `/bin/sh` 写到可控位置，函数指针换成 `system` → getshell。

### 5. exp 开头（决定堆布局）
```javascript
tmp1 = new ArrayBuffer(0x800);
tmp5 = new ArrayBuffer(0x800);
ab1  = new ArrayBuffer(0x800);
ta1  = new BigUint64Array(ab1);
tmp2 = new ArrayBuffer(0x10);
tmp3 = new ArrayBuffer(0x10);
tmp4 = new ArrayBuffer(0x10);
ab1_f = ab1.transfer();          // 触发漏洞：ab1 被 detached，但 ta1 的视图没更新
ta1_f = new BigUint64Array(ab1_f);
ab1_f = null; ta1_f = null;      // 让 chunk 进 tcache，旧 view 变 UAF
```

作者特别提醒：**输入文件里的变量数量、内容、注释大小都会影响堆布局**，所以 exp 必须整体照抄微调。

## 脚本
`exp.js`（QuickJS 脚本形式，通过靶机 stdin 提交）。

## flag
公开题解未给出 flag 明文。

## 备注
- 本题初赛分值榜第 3（374 分，nese.team 统计）。
- 「AI 添加的小功能」= `ArrayBuffer.prototype.transfer`，这是 2024 年才进入规范的 API；出题人让 AI 实现它，而 AI 漏掉了 detach 旧视图这一步 —— 题目彩蛋。
