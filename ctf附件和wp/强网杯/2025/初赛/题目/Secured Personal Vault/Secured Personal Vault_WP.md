---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: Secured Personal Vault
方向: Misc
来源: https://github.com/CTF-Archives/2025-qwbs9-quals
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# Secured Personal Vault / Misc

## 题面
> Another friend of mine writing a secure vault manager, I somehow got a crash when I tried accessing another process's secret. He also left a note: "a secure vault without a leak..."

与 Personal Vault 同系列的 Windows 内核/驱动取证题（「a secure vault without a leak」暗示出题人认为没有信息泄露，实际有）。

## 分析
**公开题解未检索到。**

已知信息：
- 附件在百度网盘（`https://pan.baidu.com/s/1Lo45kFwSwrXzm52GEv5zdw`，提取码 `GAME`），本机未下载；
- 参考同系列 Personal Vault 的解法（W&M）：Windbg 打开转储 → 定位 `personalVaultKernel.sys` → 追踪 mailslot 通信；并且 flag 在转储里以 **UTF-16** 形式存在，可用 FileLocator Pro / `strings -el` 搜 `flag{` 命中（非预期解）。
- 本题题面多了「a secure vault without a leak」，可能正是针对 Personal Vault 的非预期解做了修补，需要真正逆出加解密流程。该部分无公开 WP。

## 待补
- 附件获取（百度网盘）；
- 预期解：`Secured*` 版本驱动的收窄点在哪、如何从 mailslot/共享内存构造跨进程读取并解出 secret。
