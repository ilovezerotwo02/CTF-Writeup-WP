---
赛事: 第三届「长城杯」网数智安全大赛（防护赛）总决赛
年份: 2026
阶段: 决赛
题目: （公共技术札记，非单题）
方向: Pwn / glibc 堆机制
来源: https://foxmiao.fun/posts/ccb/2026-ccb决赛-creditmarket-wp高版本glibc学习/（foxmiao，2026-05-01）
抓取时间: 2026-12-13
完整度: 完整
---

# GLIBC 2.41 → 2.43 堆机制变更札记

第三届长城杯决赛两道堆题（`shop` / `CreditMarket`）都跑在 **GLIBC 2.43**（Ubuntu 26.04 的 libc）上。
这几版之间的改动直接决定了「哪些老招式还能用」，所以单独留一份札记。

> 主要参考：jiegec《glibc 内存分配器》<https://jia.je/kb/software/glibc_allocator.html#tcache-thread-local-cache>
> 及 foxmiao 的源码走读。

## 一、节奏

- **2.39 与 2.40 的 `malloc.c` 完全一致**，没有实质变化。
- **从 2.41 开始改动大幅**。

## 二、GLIBC 2.41

### 1. tcache 判定逻辑被封装成一组函数

原本散落在 `_int_malloc` / `_int_free` / `calloc` 各处的
「算 `tc_idx` → 判空 → 取/存」被收敛成 `tcache_available` / `tcache_get_n` / `tcache_put_n` 一类。

部分函数只是过渡形态——**2.42 又对 tcache 做了一次重构**。

### 2. `calloc` 开始走 tcache

因为取块逻辑被封装、变得容易，`calloc` 自 **2.41 起也会默认使用 tcache**。

> 这对 `shop` 题很关键：不能再假设「calloc 一定从 top 切」。
> 但 `calloc` 仍然会**清零内存**，这一点才是它在本题真正的约束。

### 3. `_int_free` 被拆成多个小函数

```text
GLIBC 2.40 _int_free
├── 基础检查
├── tcache 逻辑
├── fastbin 逻辑
├── normal merge
│     └── _int_free_create_chunk
│             └── 统一进入 unsorted bin
└── mmap munmap

GLIBC 2.41 _int_free
├── _int_free_check
├── tcache_free
└── _int_free_chunk
      ├── fastbin
      ├── normal merge
      │     └── _int_free_create_chunk
      │           ├── large chunk -> unsorted bin
      │           └── small chunk -> smallbin      ← 变了
      └── mmap munmap
```

**关键后果**：符合 smallbin 大小的堆块**直接进 smallbin，不再先经 unsorted bin**。
所以老套路「填满 tcache 就能拿到 unsorted bin 里的 chunk」在 2.41+ 失效。
想进 unsorted，块必须够大（large chunk）。

## 三、GLIBC 2.42

### 1. `counts[]` 被删除，改为 `num_slots[]`

| 版本 | 结构 | 语义 |
|---|---|---|
| ≤2.41 | `counts[64]` | 统计每个 size 已缓存的 tcache 块数 |
| ≥2.42 | `num_slots[]` | 统计每个 size「**还能放入多少块**」 |

同时 tcache 被拆成两套：
- `tcache_smallbin` —— 与原来逻辑一致；
- `tcache_largebin` —— 新增机制，维护某个 **size 段**的链表。

### 2. `tcache_largebin`：不能简单头插

因为它要往某个链表的**中段**插入，且 `next` 经过 safe-linking，所以加了定位与处理：

```c
// 在 large tcache bin 的链表里，找到第一个 chunk size >= nb 的位置
static __always_inline tcache_entry **
tcache_location_large (size_t nb, size_t tc_idx, bool *mangled)
{
  tcache_entry **tep = &(tcache->entries[tc_idx]);
  tcache_entry *te = *tep;
  while (te != NULL
         && __glibc_unlikely (chunksize (mem2chunk (te)) < nb))
    {
      tep = & (te->next);
      te = REVEAL_PTR (te->next);
      *mangled = true;
    }
  return tep;
}

// 按顺序插入（不是简单头插！）
static __always_inline void
tcache_put_large (mchunkptr chunk, size_t tc_idx)
{
  tcache_entry **entry;
  bool mangled = false;
  entry = tcache_location_large (chunksize (chunk), tc_idx, &mangled);
  return tcache_put_n (chunk, tc_idx, entry, mangled);
}

static __always_inline void *
tcache_get_large (size_t tc_idx, size_t nb)
{
  tcache_entry **entry;
  bool mangled = false;
  entry = tcache_location_large (nb, tc_idx, &mangled);

  if ((mangled && REVEAL_PTR (*entry) == NULL)
      || (!mangled && *entry == NULL))
    return NULL;
  return tcache_get_n (tc_idx, entry, mangled);
}
```

### 3. double free 检查加强

之前只查**单个 size 的链表**，2.42 会**扫描所有 size 的链表**。
→ 传统 `free → 改 size → free` 通不过检查。

### 4. `malloc` 流程拆分

分为初始化 tcache 的 `__libc_malloc` 和不初始化的 `__libc_malloc2`。

### 5. 打 `tcache_perthread_struct` 变容易了

改为 `num_slots` 计数后，**不需要伪造 `counts` 数组里的计数，只要保证 `entries` 数组不为 0**。

- 2.41：`tcache_available` 还要检查 `counts` 数组；
- 2.42：除常规检查外几乎没有安全检查。

### 6. ★ largebin attack 正式落幕

**2.42 补全了 unsorted bin → largebin 的双向链表检查**，
这意味着横跨一个时代的 **largebin attack 从此不可用**。

> `shop`/`CreditMarket` 的两份题解都因此绕开 largebin，改打 `tcache_perthread_struct`。

（同时 2.42 也补全了 fastbin 的安全检查，但下一版 fastbin 就被删了。）

## 四、GLIBC 2.43

### 1. ★ fastbin 被彻底删除

**2.43 移除了所有与 fastbin 相关的机制**，此后再无 fastbin。

### 2. `mmap_chunk` 结构规范化 + huge page 支持

`mmap_chunk` 的 `prev_size` 处新增 **`hp_flag`（huge_page）**，与 `prev_inuse` 一样占用 `0x1` bit。

因引入 huge page，THP 模式的源码改为**页向上对齐（缩减 size）**，
而非原来的页向下对齐（扩充 size）。

### 3. ★「TCACHE is never NULL」——首次 malloc 不再初始化 tcache

2.43 给 tcache 设了三个状态：

| 状态 | 含义 |
|---|---|
| `inactive` | 还没决定是否分配真正的 tcache |
| `disabled` | tcache 被禁用 |
| 其他值 | 真正 live 的 tcache |

**首次 `malloc`/`calloc` 不再初始化 tcache**，真正的初始化交给 **`free`**。

后果（对 CTF 是利好）：`tcache_perthread_struct` 不再默认是 `slot_0_chunk`，
**堆溢出之类的漏洞可以直接打到 `tcache_perthread_struct` 上**。

流程：

```text
第一次 free
-> num_slots 为 0，放不进去
-> 发现 tcache 处于 inactive
-> 初始化真实 tcache
-> 重新 free
```

（`__libc_free` 末尾判断 `tcache` 为 `inactive` 就初始化。）

### 4. `tcache_get_large` 补上 `nb == chunksize` 条件

举例：某个 `tcache_largebin` 链表存了 `0x500 → 0x600 → 0x800`，此时 malloc `0x580`：

- **2.42**：`tcache_location_large` 找到第一个 ≥ `0x580` 的块，即 `0x600`，**直接返回 0x600**（可以拿到比申请尺寸更大的块）；
- **2.43**：同样定位到 `0x600`，但在 `tcache_get_large` 里过不了 `nb != chunksize(te)` 检查，
  **返回 NULL**。

作者标注：此结论仅从源码分析，未实际验证；若成立则是一个出题素材。

## 五、对第三届长城杯决赛两题的直接含义

| 老招式 | 2.43 状态 | 替代 |
|---|---|---|
| largebin attack 改 `_IO_list_all` | ❌ 已封（2.42 补双向检查） | 打 `tcache_perthread_struct` |
| fastbin dup / fastbin attack | ❌ fastbin 已删 | — |
| `free → 改 size → free` 造 double free | ❌ 2.42 全链表扫描 | — |
| 填满 tcache 拿 unsorted | ⚠️ 2.41 起 small 块直接进 smallbin | 用 large chunk / house of orange 改 top size |
| house of apple / 打 IO 流 | ⚠️ 若程序用 `_exit` + `write` 则触发不到 | 泄 `environ` 打返回地址 |
| 打 `tcache_perthread_struct` | ✅ 变容易（不需伪造 `counts`） | — |
| `calloc` 一定从 top 切 | ❌ 2.41 起走 tcache | 但 `calloc` 仍清零，布局要避开 |

## 参考

- <https://foxmiao.fun/posts/ccb/2026-ccb决赛-creditmarket-wp高版本glibc学习/>
- <https://jia.je/kb/software/glibc_allocator.html#tcache-thread-local-cache>
