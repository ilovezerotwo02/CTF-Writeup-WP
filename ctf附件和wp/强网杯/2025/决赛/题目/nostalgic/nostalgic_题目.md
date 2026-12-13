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
