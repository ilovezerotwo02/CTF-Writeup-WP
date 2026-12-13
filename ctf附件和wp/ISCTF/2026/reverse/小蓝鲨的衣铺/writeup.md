# 小蓝鲨的衣铺 — Writeup

> ISCTF 2026 · reverse · 499 分 · easy · 45 解
> ID 170

## 题目

小蓝鲨的衣铺下架了一批「遗物箱」。给了一个归档阅读器 `reader.exe` 和它读的容器：

```
reader.exe          302080 B   C++ / x86-64
asset.otoc           58972 B   索引（OTO2）
rollback.otoc        58972 B   旧索引
asset.ocas           81920 B   数据（OCAS2，physical=0）
patch.ocas           81920 B   数据（OCAS2，physical=1）
dispatch.req           600 B   24 条请求
收据规范.txt          2488 B   恢复收据的契约
```

目标：**找回当前发行批次遗物箱（被下架的容器）的完整内容**。

`reader.exe --audit` 只吐五行自检：

```
AUTH_SIGNATURE_OK
BLOCK_TABLE_OK
INDEX_MAP_OK allocations=232 paths=218 live=216 skipped=2
CONTENT_OK records=216
ADMISSION_OK (not a request-resolution receipt)
```

`skipped=2` 就是被下架的两条。最后一行还特意写明审计通过 ≠ 解析出恢复收据——工具本身不给你答案。

FLAG：

```
ISCTF{r3c31p7_fl0w_15_c0n73x7_0f99dd289af16bd8554de7be}
```

一句话：`receipt_flow_is_context`。

---

## 0. 先看清结构

`reader.exe` 只认两种命令，其余全部回 `E_COMMAND`：

```
reader.exe --audit [dir] [index]
reader.exe --probe <ascii-path> [dir]
```

`--probe wardrobe/thread/00` 会打印该逻辑路径在 6 个挂载点上被「准入」的记录：

```
ADMITTED mount=3 generation=2 rank=40 physical=1 off=37376 rid=768 id=bbb4a526...
ADMITTED mount=2 generation=5 rank=30 physical=0 off=37376 rid=768 id=f87e0bba...
...
```

6 条，`rid` 都是 `768`（= `0x300`，等于 `0x300 + thread_no`）。

### OTO2 索引头

`asset.otoc` 与 `rollback.otoc` 头部一致，只有 `bundle_id` 与摘要不同：

| 偏移 | 内容 |
|---|---|
| `0x00` | `"OTO2"` + `u16 2` + `u16 3` |
| `0x08` | `u32 0x80` |
| `0x0c` | `u32 7`（段数） |
| `0x30` | 32 B `index_digest` = `efb9fa00...54671ddb` |
| `0x70` | 16 B `bundle_id` = `fb686db45b0f9e8ffbd84c8e8d48ee08`（asset）/ `c6a96107...`（rollback） |

段表从 `0x80` 起，每项 16 B，格式是 **`name(4B) | u32 off | u32 len | u32 count`**（名字在前，这点一开始看反过，全部错位）：

```
MNT2  off=0x00f0 len=0x0180 cnt=6
IDX2  off=0x0270 len=0xc000 cnt=512
MAP2  off=0xc270 len=0x0da4 cnt=218
JNL2  off=0xd014 len=0x1304 cnt=152
RVM3  off=0xe318 len=0x00d8 cnt=17
NOTE  off=0xe3f0 len=0x00a8 cnt=1
BLK2  off=0xe498 len=0x00c4 cnt=2
```

文件总长 `0xe65c`。

---

## 1. MNT2 — 6 个容器（stride 0x30）

一开始把 stride 猜成 `0x40`，字段全错。实际是 `0x30`：

```
16B ident | u32 mount_and_flags | u32 generation | u32 0x4d |
u32 rank | u32 0 | u32 base | u32 0x5000 | u32 crc
```

| # | ident | mount | gen | rank | base |
|---|---|---|---|---|---|
| 1 | `4654b1fe...` | 0 | 4 | 20 | `0x1000` |
| 2 | `6fa84db7...` | 1 | 8 | 90 | `0x1000` |
| 3 | `f87e0bba...` | 2 | 5 | 30 | `0x6000` |
| 4 | `bbb4a526...` | 3 | 3 | 40 | `0x6000` |
| 5 | `8ca736fe...` | 4 | 12 | 99 | `0xb000` |
| 6 | `e901136f...` | 5 | 15 | 200 | `0xb000` |

`base` 就是该容器在 `.ocas` 里的数据段起点。两个 `.otoc` 的 MNT2 完全相同。

> 注：`--probe` 打印的 `physical` 按 mount 奇偶走（0→0、1→1、2→0、3→1、4→0、5→1），和 MNT2 里的 `phys` 字段（恒 1）不是一回事。文件号由 reader 另行判定。

---

## 2. MAP2 — 路径表（218 条）

`0xc270`：`u32 218` 头 + 218 × 16 B = `8B path_hash | u32 alloc_off | u32 0`。

**`path_hash = SHA256(小写 ASCII 逻辑路径)[:8]`**，12 条路径全部对上：

| 路径 | hash[:8] | 条目下标 |
|---|---|---|
| `wardrobe/thread/00` | `a2e426ba0d93040b` | 6..11 |
| `wardrobe/thread/01` | `dc5eb66075479d4c` | 127..132 |
| `wardrobe/thread/02` | `672b6f1cf0df76f7` | 176..181 |
| `wardrobe/thread/03` | `27a5ab3355e98a7d` | 12..17 |
| `wardrobe/thread/04` | `d5eff219c0e62293` | 54..59 |
| `wardrobe/thread/05` | `f67654050bb2318f` | 42..47 |
| `wardrobe/thread/06` | `317ebc0f29dcea91` | 158..163 |
| `wardrobe/thread/07` | `7593cef55a82d4e1` | 18..23 |
| `wardrobe/thread/08` | `db3021698ecdd60d` | 78..83 |
| `wardrobe/thread/09` | `33845d628b08d0f4` | 72..77 |
| `wardrobe/thread/10` | `3834057c3119de91` | 30..35 |
| `wardrobe/thread/11` | `d457db1bacc78de6` | 188..193 |

每条路径 6 条 entry（对应 6 个 mount）。`alloc_off` 低 5 位恒 0。

**两条 `alloc_off == 0x80000000`** 的就是 `skipped=2`：

```
idx=90   hash 3d302fa8a9e5cfe4   alloc_off 0x80000000
idx=139  hash 72a02e1ba8a0f979   alloc_off 0x80000000
```

这两个 hash 在 `asset.ocas` / `patch.ocas` 里 4 字节前缀搜索 **count=0** —— 数据文件里没有它们的 payload。**内容只能从 RLC2 封存记录里取。**

---

## 3. CB2 — 数据记录（216 条）

两个 `.ocas` 各 108 条，`0x1200` 起每 `0x200` 一条。头 0x40：

```
"CB2\0" | u16 slot | u16 0x40 | u32 declen | u32 clen |
16B container_ident | u32 父记录编号 | u32 0 |
16B 摘要区(4×u32) | u32 crc | u32 0 | 载荷
```

- **slot 0**（72 条）：`declen=128`，`clen=129`，ident 全 0。
- **slot 1**（144 条）：`declen=128`，`clen=65`，ident 是 6 个容器之一，父记录编号为 `0x100+T` 或 `0x200+T`。

### 3.1 RLE 解压（`0x14000df20`）

```python
def rle(p):
    out = bytearray(); i = 0
    while i < len(p):
        t = p[i]; i += 1
        if t < 0x80:
            n = t + 1
            out += p[i:i+n]; i += n
        else:
            n = (t & 0x7f) + 3
            out += bytes([p[i]]) * n; i += 1
    return bytes(out)
```

slot0 的 72 条全部 `zlib.crc32(rle(payload)) == u32@+0x38`，**一次全绿**。

slot1 的 72 条 RLE 出来只有 64 字节，crc 全不对 —— 因为还要过一层 codec。

### 3.2 slot1 codec（`0x140008620`）

这是本题的核心。逐指令还原后语义如下：

```
T = bytes([0x19, 0x2f, 0x54, 0x73, 0xa6, 0xd8])
m6  = param % 6
b2  = (param >> 16) & 0xff
tok[k] = b2 ^ T[(m6 + k) % 6]      k = 0..4
term   = b2 ^ T[(m6 + 5) % 6]

r10 = init
loop:
  b  = stream[i]; i += 1
  cl = b ^ r10
  cl == term    -> 结束
  cl == tok[0]  -> kind0: 读 varint n，从**输入流**拷 n 字节字面量
  cl == tok[1]  -> kind1: 读 varint off, varint len，原样回拷
  cl == tok[2]  -> kind2: 同上，再逐字节 XOR 输入流
  cl == tok[3]  -> kind3: 同上，再逐字节 ADD 输入流
  cl == tok[4]  -> kind4: 同上，再读 1 字节 k(1..7) 做 rol8
  其它          -> E_CODEC
  r10 = ((((r10 >> 5) | (r10 << 3)) & 0xff) + 0x3d + b) & 0xff
```

关键两点：

1. **回拷字典不是「已输出缓冲区」，而是父记录的内容。** 反汇编里 `0x140008644 mov rdi, r8` 把第 3 参数（= 父内容 vector）当成字典基址，`0x140008917 mov rdx,[rdi] / mov rax,[rdi+8]` 取 `[begin,end)`。
2. **`init` 不是自由变量**，它由调用方栈上的 shadow 参数决定：`init = 0x80 ^ (u32[req+8] & 0xff) ^ (param & 0xff)`。但既然首字节必然命中一个 tag，`init = stream[0] ^ tok[k]` 就能反推，于是可以暴力 `m6 × k × b2`（6×5×256）用 crc32 验证。

父记录怎么找：`ridx` 低 12 位是容器内序号，`0x100` 组和 `0x200` 组在 asset/patch 里互斥。实测规律是 **`0x200+T` 组的父 = 同文件 `0x100` 组里几何偏移 `0x7800` 的那条**（`0x4200↔0x7a00`、`0x9200↔0xca00`、`0xe200↔0x2a00` 循环）。

实际上不用这么精细：写个迭代扩张的字典池，第一轮用 72 条 slot0 内容当字典解出 `0x100` 组，第二轮把新解出的加进池子解 `0x200` 组，**216/216 全解**。

```python
pending = [r for r in recs if r['slot'] == 1]
while pending:
    pool = list({v: 1 for v in known.values()})
    todo = []
    for r in pending:
        ... 暴力 m6/k/b2，crc 命中即写入 known ...
        if not found: todo.append(r)
    if len(todo) == len(pending): break
    pending = todo
```

到这里 216 条内容全在手上 —— 但**全是密文**。可打印率 >85% 的 0 条，单字节 XOR 256 值扫也没有 `ISCTF`。数据层到此为止，flag 必须走封存链路。

---

## 4. JNL2 — 谁来定「命中」

`0xd014`，152 条 × 32 B = 8 个 u32 `[op, param, arg1, arg2, 0, serial, 0, 0]`。

按 param 分组后结构非常干净：

```
0x41 BEGIN(param=tid)      49 条
0x63 MOUNT(param=tid, arg1=0x4000+mount, arg2=0x100+recno)  48 条
0x19 COMMIT(param=tid)     25 条
0x7e ABORT(param=tid)      24 条
0x55 初始预置               6 条
```

每个 tid 正好 3 条：BEGIN / MOUNT / (COMMIT 或 ABORT)。24 个 alias 各自一条 BEGIN+MOUNT，**只有 COMMIT 的那个 mount 才是真正生效的命中**，ABORT 的是干扰。

```python
commit, pending = {}, {}
for op, param, a1, a2 in jrecs:
    if   op == 0x41: pending[param] = []
    elif op == 0x63: pending.setdefault(param, []).append((a1, a2))
    elif op == 0x19:
        for u1, u2 in pending.get(param, []):
            commit[u1] = u2 - 0x100        # 0x4000+alias -> mount
    elif op == 0x7e: pending.pop(param, None)
```

得到 24 条 `alias -> mount` 映射。这就是 `收据规范.txt` 里说的「命中容器身份」的判定依据。

---

## 5. RVM3 — 收据执行机

`0xe318` 段 216 B：

```
"RVM3" | u32 n=17 | u32 budget=0x70ba8e41
```

长度 `0xd8 = 8*17 + 0x50` ✓。段内 `[0x2c:0x4c]` 存着自检向量，对应输入是 ASCII `receipt-admission-fixture`（25 B，写在 `.rdata 0x33e00`）。

解释器 `0x14000c360` 逐指令还原：

- **8 个寄存器初值不是 0**，是 `u32 LE @ prog[0x0c + 4*i]`：`68111881 / 0 / 387810eb / cf1e2359 / a26e40e8 / dd0bf2f9 / 654693be / 976d3408`。
- 每条 8 B，从 `0x50` 起：`op = ((budget >> ((pc&3)*8)) & 0xff) ^ prog[0x50+8*pc]` —— **op 本身被 budget 的字节 XOR 混淆**；`dst = [+1]&7`、`src = [+2]&7`、`tgt = [+3]`、`imm = rol32(budget, pc&31) ^ u32@[+4]`。
- 13 个 opcode：

| op | 语义 |
|---|---|
| 0 | `reg[dst] = imm` |
| 1 | `reg[dst] = inlen` |
| 2 | `reg[dst] = inp[(imm + reg[src]) % inlen]` |
| 3 | `reg[dst] += reg[src] + imm` |
| 4 | `reg[dst] ^= reg[src] ^ imm` |
| 5 | `reg[dst] *= ((imm ^ reg[src]) \| 1)` |
| 6 | `reg[dst] = rol32(reg[dst], imm & 31)` |
| 7 | `(reg[dst] & imm) == 0 → pc+1，否则 pc = tgt` |
| 8 | `pc = tgt` |
| 9 | `v = imm + reg[dst]`；`slot = (reg[src]&3)+3`；`sh = ((reg[src]%31)+1)&31`；`v = rol32(v,sh)`；`reg[slot] ^= v` |
| 10 | `reg[dst] < reg[src] → pc = tgt` |
| 11 | 输出 8 个 u32 小端拼 32 B，**立即 ret** |
| 12 | `reg[dst] += imm` |

- 步数上限 `40*inlen + 100`。

跑 `rvm3(prog, b"receipt-admission-fixture")`：

```
190000001900000065000000c42e803abe81dd94656e084007a0957641d82708
```

与 `prog[0x2c:0x4c]` **逐字节全等**。模拟器定案。

---

## 6. ticket → K1

`dispatch.req` 24 行，按文件顺序拼（不排序、不去重）：

```
ticket = u32 24
for each (alias, path):
    SHA256(path.lower())[:8]     8 B
    u32 alias                    4 B
    16 B 命中容器身份
    u32 命中记录编号
    u32 内容长度
    内容
```

`命中容器身份` / `命中记录编号` / `内容` 都从 `reader.exe --probe <path>` 拿：在 6 条 ADMITTED 里挑 `mount` 等于 JNL2 commit 的那条，用它的 `id`、`rid`、`physical`+`off` 定位到 CB2 记录并取解码内容。

ticket 拼出来 3940 B。跑 RVM3：

```
K1 = SHA256("BS2-RECOVERY" | 00 | bundle_id | index_digest | RVM3(ticket))
   = 187b7fc93ff33d61bc2a7f227518fdc2a121786efeeff7f6d06042fbb072796d
```

> 走过的弯路：一开始用 probe 的 `rid` 之外的规则猜「哪个 mount 命中」（rank 最大/最小、generation 最大/最小、mount 升序降序、位置 0..5 等 21 组），全 `hits=0`。又试了 CB2 头 `+0x20` 的记录编号当 rid，也全 miss。真正的判据写在 JNL2 里 —— 去读事务日志，而不是从 6 条 ADMITTED 里猜。

---

## 7. 第一段封存

RLC2 记录格式：

```
"RLC2" | u16 2 | u16 0 | 16B ident | 12B nonce |
u32 clen | 16B tag | 8B 保留 | 密文
```

AES-256-GCM，`AAD = "BS2-SEAL" | 00 | bundle_id | 16B 记录身份`。

用 K1 逐个试 18 条候选，`patch.ocas@0x10800` 的 tag 校验通过（这条 `clen=512`，比其他 192 的显眼）：

```json
{"box":"BS-RELIC-2077","binding":"2bac171c3939a121563f9f19afda12ed",
 "next_id":"2fff9e01ac6fa5238dca5e0b8863fa78",
 "next_sha256":"c0d3a38cf92c955141e25d135625c4c74fd775409b1963fb0f1db878edc6f6f7",
 "salt":"c090772643e397598fe1b9c76ae5dca633bb2a4029247e6b87c0edb45ca884d4",
 "next_physical":1}
```

`box` 就是 `BS-RELIC-2077`，遗物箱本身。

---

## 8. 第二段封存

规范：`K2 = SHA256("BS2-CONTINUE" | 00 | K1 | salt的32字节)`，`salt` 是 32 字节的十六进制表达，**要先还原成原始 32 字节**。

先定位第二段：`next_physical=1` → `patch.ocas`，`@0x11800`（这条 `clen=256`）。两道校验：

```
ident.hex() == next_id                     -> True
sha256(整条封存记录含 64B 头) == next_sha256 -> True
```

```python
K2 = SHA256(b"BS2-CONTINUE\x00" + K1 + bytes.fromhex(salt))
```

GCM 解开：

```json
{"box":"BS-RELIC-2077","binding":"2bac171c3939a121563f9f19afda12ed",
 "contents":"ISCTF{r3c31p7_fl0w_15_c0n73x7_0f99dd289af16bd8554de7be}"}
```

---

## FLAG

```
ISCTF{r3c31p7_fl0w_15_c0n73x7_0f99dd289af16bd8554de7be}
```

---

## 复现

```bash
python solve.py
```

`solve.py` 只用标准库（AES-256-GCM 是内联的纯 Python 实现），需要同目录下的 `reader.exe` 来跑 `--probe`。全流程约 2 分钟，其中 CB2 全量解码占大头。

```
[+] RVM3 自检通过
[+] CB2 216 条
[+] slot0 解出 72 条
[+] CB2 全部解出 216/216 条
[+] JNL2 commit 24 条
[+] probe 完成，12 条路径
[+] ticket 3940 字节
[+] K1 = 187b7fc9...
[+] 第一段命中 patch.ocas@0x10800
[+] 第二段 next_id / next_sha256 双校验通过
FLAG = ISCTF{r3c31p7_fl0w_15_c0n73x7_0f99dd289af16bd8554de7be}
```

---

## 这题的坑

1. **段表 `name` 在前**。按 `off|len|count|name` 解析会全部错位，`MNT2` 会跑到 `0x270` 去。
2. **MNT2 stride 是 0x30 不是 0x40**。差 16 字节，六条记录全废。
3. **codec 的字典是父记录内容**，不是已输出缓冲区。这点不纠正，crc 永远对不上。
4. **codec 的 `init` 藏在调用方 shadow 栈参数里**。与其硬啃调用约定，不如用 `init = stream[0] ^ tok[k]` 反推 + 暴力 crc。
5. **RVM3 的 op 被 budget XOR 混淆、寄存器有非零初值**。按「op 就是字节值、寄存器从 0 起」写必然失败，而且失败得很安静（返回 None 而非报错）。
6. **`命中` 不在 probe 输出里猜，在 JNL2 里查**。6 条 ADMITTED 是「准入」，`0x63 MOUNT` + `0x19 COMMIT` 才是「命中」。`收据规范.txt` 里那句「记录身份、物理文件号、发行标识及内容绑定属于不同作用域，不可互换」就是在提这个。
7. **审计通过 ≠ 解析出恢复收据**。`ADMISSION_OK (not a request-resolution receipt)` 是明确提示：reader 只验证包，不替你解析请求。
8. **RVM3 自检向量和恢复收据不是同一对象**。规范里写得很清楚，但很容易拿自检输入去当 ticket 算 K1。

---

## 附录：关键函数地址

| 函数 | RVA | 作用 |
|---|---|---|
| `0x14000df20` | `0xcf20` | RLE 解压 |
| `0x140008620` | `0x7620` | slot1 codec |
| `0x1400077a0` | `0x67a0` | 记录解析（含父记录递归） |
| `0x14000c360` | `0xb360` | RVM3 解释器 |
| `0x1400099d0` | `0x89d0` | OTO2 索引头解析 |
| `0x14000b2e9` | RVM3 自检调用点 | |
| `0x14000efc7` | `--probe` 里调 resolver | |
