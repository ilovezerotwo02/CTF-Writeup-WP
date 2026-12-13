---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: babybus
方向: Pwn
来源: https://github.com/CTF-Archives/2025-qwbs9-quals
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# babybus / Pwn

## 题面
> 宝宝巴士，快乐启蒙

## 附件构成
- `qemu-system-x86_64`（32.8 MB）：**改过的 QEMU**，这是漏洞所在；
- `docker-entrypoint.sh` / `run.sh` / `Dockerfile`：启动一套 QEMU 虚拟机；
- `README.md`（155 字节）。

## 分析
**公开题解未检索到。**

已知线索：
- 题目名「宝宝巴士」+ 附件是自编译 QEMU → 典型的 **QEMU 逃逸**题（guest → host）；
- 出题人通常会在 QEMU 的某个设备模型（`hw/misc/`、`hw/char/`、`hw/virtio/`）里埋一个越界写/整数溢出，guest 通过 MMIO/PIO 触发；
- 32.8 MB 的体积说明是 `--enable-debug` 或带符号编译，可以直接 `strings` / IDA 定位自定义设备。

## 待补
- `README.md` 内容（155 字节，可能写了设备信息）；
- 对比官方 qemu-system-x86_64 找新增/被改的 device（bindiff 或 `strings` 找自定义设备名）；
- 在 guest 里写驱动/内核模块触发 MMIO，构造堆喷 + 劫持 host 的 vtable/函数指针。

## 备注
- 本题初赛分值榜第 1（412 分，nese.team 统计），是初赛最难的题之一，公开题解确实很少。
