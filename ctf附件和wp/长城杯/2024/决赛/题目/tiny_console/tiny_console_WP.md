---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: tiny_console
方向: PWN
来源: https://yxfzedu.com/article/12994
抓取时间: 2026-12-13
完整度: 摘要
---

# tiny_console · 长城杯 2024 决赛

## 题面

QEMU 内核题。附件目录含 6 个 entry：

```
attachments/
attachments/Dockerfile
attachments/game
attachments/zImage
attachments/start.sh
attachments/rootfs.cpio
```

`start.sh` 是启动脚本（典型 `qemu-system-x86_64 -kernel zImage -initrd rootfs.cpio ...`），`game` 是内核模块或用户态交互程序。

## 分析方向

QEMU 内核题的常规路径：

1. `start.sh` 里读出 QEMU 参数，确认 `-m`、`-append`（`console=ttyS0`、`kaslr` 是否开启）、`-device` 挂载的 MMIO 设备地址。
2. `rootfs.cpio` 解包 → `cpio -idmv < rootfs.cpio`，看 `/etc/init.d/rcS` 的启动流程、有没有 `insmod` 加载的自定义模块。
3. 若在 `rootfs/lib/modules/` 里有 `.ko`，用 IDA 按 vmlinux 的 `__this_module` 结构识别 `file_operations`，找 `ioctl` / `read` / `write` 的越界点。
4. `game` 若是用户态程序，直接 `checksec` + IDA，通常是 `/dev/xxx` 设备的操作封装。
5. QEMU 设备题的经典漏洞族：**MMIO 寄存器偏移未做边界校验**，导致 `read` 时可以越界读到相邻内存。

**已确认的关键手法**：本题涉及 **qemu MMIO 偏移常量**（见下方「技术要点」），需要在内核模块的 `mmio_read`/`mmio_write` 里找到未校验的寄存器索引，通过构造超出设备结构体范围的偏移把相邻对象地址读出来，绕过 KASLR。

## 技术要点（来自 yxfzedu 12994 的记录）

- 题目本体是 QEMU 虚拟设备的 MMIO 交互，攻防点集中在寄存器偏移校验缺失。
- 需要从 `start.sh` 里确认设备的 MMIO base，再在模块里找 `MemoryRegionOps` 的 `.read`/`.write` 回调。
- 偏移常量必须与设备结构体布局对齐才能命中目标字段（否则读到的是 padding 或下一个字段）。

## 状态

`完整度: 摘要` —— 附件与赛题形态已核实（6 个 entry 全部真实存在），但公开渠道**没有完整 exp**。上述分析路径是内核 PWN 通行套路，不代表本题的实际漏洞位置。缺完整 exp 时不臆造具体偏移数值。

## 参考

- yxfzedu《2025 长城杯总决赛题解》 <https://yxfzedu.com/article/12994>（四题速览：interpreter / orw / ccb-dev / tiny_console）
- 附件本体：`attachments/pwn-tiny_console.zip`（20,864,500 B，6 entry 已校验 `testzip()` 通过）
