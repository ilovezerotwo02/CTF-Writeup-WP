---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: go2php
方向: Pwn
来源: https://github.com/CTF-Archives/2025-qwbs9-quals
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# go2php / Pwn

## 题面
> 小强在用这个php拓展时遇到了些问题，你能帮他解决一下吗。

## 附件构成
- `go2php.so`（1,806,680 字节）：**Go 写的 PHP 扩展**（`cgo` 导出的 PHP module），这是本题核心；
- `catflag`（16,184 字节）：setuid 帮手程序（读 flag）；
- `index.php`、`php.ini`、`monitor.sh`、`start.sh`、`Dockerfile`、`flag.txt`：运行环境。

## 分析
**公开题解未检索到。**

已知线索与合理方向：
- 题目形态是「PHP 扩展里嵌 Go」，Go runtime 的堆/栈管理（goroutine stack、`mheap`、`mcache`）与 C 侧扩展共存，是典型的**内存安全交叉区**：
  - Go 的对象会被 GC 移动/回收，如果 C 侧持有裸指针（`C.CString` / `unsafe.Pointer`）不 `runtime.KeepAlive`，就会出现 UAF；
  - 扩展把 PHP 的 `zval` 传给 Go 再回传，数组/字符串长度被 Go 侧改写时可能造成越界读写；
- `catflag` 是 setuid，说明最终目标是**通过扩展的内存破坏拿到 `catflag` 的执行**（或直接读旗）。

## 待补
- `strings go2php.so | grep -i go1` 确认 Go 版本；
- 用 `nm -D go2php.so` 找导出的 PHP 函数（`get_module` / `zif_*`）；
- 定位 Go 与 C 交互的边界（`cgo` 导出符号），找未做的长度检查或未 `KeepAlive` 的指针；
- 写 PHP 脚本触发并构造 ROP/任意写拿到 `catflag`。
