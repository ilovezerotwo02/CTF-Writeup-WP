---
赛事: 强网杯（第九届）
年份: 2025
阶段: 决赛
题目: nostalgic
方向: Pwn
来源: https://nvme0n1p.dev/posts/osx-zero-to-krw, https://github.com/CTF-Archives/2025-qwbs9-final
抓取时间: 2026-12-13
完整度: 完整
---

# nostalgic / RW · Pwn（macOS/XNU 内核 · mach port UAF）

> **注意**：线下赛官方未公开正式题面文本。以下为据公开题解（「溴化锂的笔记本」《强网杯nostalgic题解》）还原的信息。

## 题目形态

- Real World 方向，**macOS 内核**题（XNU），给一台 macOS 虚拟机（版本对应 `mach_zone_force_gc` 在 10.9 尚未禁用的年代风格）。
- 下发内容：一份内核源码 diff，`ipc_tt_org.c` → `ipc_tt.c`。
- 目标：从用户态拿到内核任意读写（tfp0），最终提权到 root（改 bsdinfo 的 `ruid = 0`）。

## diff（两处关键改动）

1. 新增函数 `port_name_to_kport(mach_port_name_t name)`，内部调 `ipc_object_copyin(current_space(), name, MACH_MSG_TYPE_COPY_SEND, &kport)`；
2. 在 `task_set_exception_ports` 的端口数组处理里：
   - 增加 `if (old_port[i] == new_port) continue;`
   - 把 `ipc_port_release_send(old_port[i])` 改成 `if (io_references > 0) ipc_port_release(old_port[i])`（`new_port` 同理）。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。

## 分析

### 1. 漏洞：send right 不再 +1，reference 直接 -1 → mach port UAF

`task_set_exception_ports` 会为每个 exception port 建立 send right。原逻辑用 `ipc_port_release_send()` 释放旧的 send right（内部会先把 send right 计数 -1，只有真正归零才释放 port）。

改后变成 `if (io_references > 0) ipc_port_release(...)`：直接走 `ipc_port_release`（reference 计数 -1），**跳过了 send right 的 +1/-1 配对**。于是：

- 连续调两次 `task_set_exception_ports`，同一个 port 的 reference 被减两次 → `ipc_port` 被 free；
- 但用户态持有的 `mach_port_name_t` 仍然有效（内核没通知任务端口表）→ 典型 **mach port UAF**。

### 2. PoC：验证 UAF

```c
mach_port_t make_port(void) {
    mach_port_t p;
    mach_port_allocate(mach_task_self(), MACH_PORT_RIGHT_RECEIVE, &p);
    mach_port_insert_right(mach_task_self(), p, p, MACH_MSG_TYPE_MAKE_SEND);
    return p;
}
```

`exhaust_refs()` 循环 8 次调用 `task_set_exception_ports(task, EXC_MASK_BAD_ACCESS, port, EXCEPTION_DEFAULT, THREAD_STATE_NONE)`。正常 port 在两次后就会消失，说明 reference 被异常消耗。

### 3. 堆喷与定位

- `mach_port_set_context(client, port, 0x133700000000 | i)` 给每个 port 打标记，之后用 `mach_port_get_context` 判定某个 slot 是否被新 port 复用；
- pipe 侧用 **`kalloc.4096`** 喷射（`voucher_swap` 用的是 `kalloc.16384`，本题要改成 4096）；
- 用 `mach_port_set_context(victim, 0x41414141)` 后扫 pipe buffer 找到标记，从而确定 pipe buffer 与 victim port 的 offset 关系。

### 4. 拿到 ipc_port 内核地址

```c
mach_port_request_notification(mach_task_self(), victim,
                               MACH_PORT_NOTIFY_PORT_DESTROYED, 0,
                               notify_port, MACH_MSG_TYPE_MAKE_SEND_ONCE,
                               &notify);
```

之后读 `readback.ip_pdrequest` 即可泄漏 `ipc_port` 地址（`ip_pdrequest` 指向 `ipc_port_request` 结构，与 port 的偏移固定）。

### 5. 任意读：伪造 `ip_requests`

```
victim_addr + offsetof(kport_t, ip_context) - offsetof(kport_request_t, name.size)
```

把 `ip_requests` 伪造成上面这个地址，再用

```c
mach_port_get_attributes(task, victim, MACH_PORT_DNREQUESTS_SIZE, &info, &count)
```

从 `name.size` 字段逐 4 字节读内存。宏形式 `KREAD(addr, out, size)`，思路参考 v0rtex。

### 6. 找 kernel_task 与 kernel_vm_map

```c
mach_port_kobject(mach_task_self(), mach_task_self(), &type, &struct_task);
```

得到当前 task 的内核地址后：

1. 先减去 `addrpem` 置换恢复真实地址；
2. 沿 `TASK_PREV_STRUCT` 双向链表遍历，逐个读 `BSD_INFO_OFFSET` → `PROC_PID_OFFSET`，找 `pid == 0` 的即 kernel_task；
3. 再读 `VM_MAP_OFFSET` 得 `kernel_vm_map`。

### 7. 造 tfp0

```c
KREAD(KERNEL_TASK + slide, &kernel_task_addr);
KREAD(kernel_task_addr + ITK_SELF, &kernel_itk_self);
```

dump 0x200 字节的 kernel task、0x100 字节的 kernel task port，然后

- `edit_proc_task()`：`memcpy` + `task->map = kernel_vm_map`；
- `edit_mach_port()`：`bzero` + `memcpy` + `ip_kobject = buffer_start_address + fake_task_offset`。

### 8. KASLR 绕过

```bash
ioreg -l | grep IOPlatformArgs
```

解析 `<...>` 里的 8 字节并反转成 hex，`slide = leaked - UNSLID_DT_ADDR`，其中常量：

```
UNSLID_REALHOST           0xffffff80008bddc0
UNSLID_IPC_SPACE_KERNEL   0xffffff80008bac80
UNSLID_KERNEL_TASK        0xffffff80008c5168
```

另外 `buf_kernel_addrperm = early_random() | 1` 的地址置换，需要用 `mach_port_kobject(host)` 反算 `addrpem`。

### 9. 提权

最终改 bsdinfo 的 `ruid = 0`（以及 `svuid`/`rgid` 等），从 shell 可 `setuid(0)` 拿 root。

## 前置条件

- `mach_zone_force_gc` 在本题系统版本中**未被禁用**（这是整个堆风水能成立的前提）；
- pipe 必须用 `kalloc.4096`。

## 脚本

- `poc.c`：`make_port` / `exhaust_refs` / spray / 标记扫描，验证 UAF 与 offset 定位
- 完整 exploit 见作者 gist「qwb 2025 nostalic real wp」（原文链接在题解中给出）

## flag

> Real World 题，判定为拿到 root，无 CTF flag。

## 备注

- 出处：https://nvme0n1p.dev/posts/osx-zero-to-krw （「溴化锂的笔记本」《强网杯nostalgic题解》，2025-11-27）。
- 原文副标题即《osx zero to krw》，章节结构：UAF 分析+验证 / 利用思路讲解 / KASLR→内核基址泄露 / 某块区域内存写入→堆风水→tfp0。
