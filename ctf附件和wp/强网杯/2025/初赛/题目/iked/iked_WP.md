---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: iked
方向: Reverse
来源: https://github.com/CTF-Archives/2025-qwbs9-quals
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# iked / Reverse

## 题面
无题面。附件是一个 4.5 MB 的 `iked` 二进制 + 一份 937 字节的 `vpn_traffic.pcap`。

## 附件构成
- `iked`：从名字看是 **IKE daemon**（IPsec 的 IKE 密钥协商守护进程），4.3 MB 说明带符号/未 strip 或静态链接；
- `vpn_traffic.pcap`：极小的抓包（937 字节，约几帧），几乎肯定是**一次 IKE 协商的关键帧**（IKE_SA_INIT / IKE_AUTH）。

## 分析
**公开题解未检索到。**

合理推断（非结论）：
- 题目要求从 pcap 里恢复 IKE 协商参数（SPI、nonce、DH 公钥、加密的 payload），再逆 `iked` 找出「密钥生成/校验上的缺陷」（例如硬编码 PSK、nonce 复用、DH 私钥泄露在二进制里、或校验被去掉），最终解密 pcap 里的 payload 拿 flag；
- pcap 只有 937 字节，意味着必须**离线重算**而不是抓更多包。

## 待补
- `wireshark` 打开 pcap 看是 IKEv1 还是 IKEv2、几个阶段；
- `iked` 的符号/字符串里找 PSK、private key、或 `strcmp` 型校验；
- 若为强网杯风格，很可能 `iked` 里有一份硬编码的私钥/PSK，直接用它解 pcap 的加密 payload。
