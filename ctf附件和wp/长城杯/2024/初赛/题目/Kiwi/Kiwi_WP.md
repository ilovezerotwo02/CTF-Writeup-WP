---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: Kiwi
方向: 威胁检测与流量分析
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、附件 Kiwi.zip
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# Kiwi · 长城杯 2024 初赛

## 题面

> 李华的电脑被植入了恶意程序，恶意程序发送了一个流量包，请你尝试根据截获的流量和病毒样本程序，获取 Windows 用户 Lihua 的登录密码。最终提交格式为 NTLM 解密后的密码，格式为 `flag{password}`。

解出 56 队 / 分值 300。附件 `Kiwi.zip`（1,409,326 B）已落盘。

## 分析方向

题名 **Kiwi** 指向 Mimikatz 的 kiwi 模块（LSASS 凭据抓取）。题目给了**流量包 + 病毒样本**，目标是还原 Windows 用户登录密码。通行路径：

1. **样本分析**：`file` 判类型，`strings -a` 找 `lsass.exe`、`sekurlsa::logonpasswords`、`mimikatz` 等特征串；IDA 看它如何抓凭据（读 LSASS 进程内存 / `MiniDumpWriteDump` / 直接调 Mimikatz 导出函数）。
2. **流量分析**：`tshark -r <pcap> -q -z conv,tcp` 看会话；重点找**回传的 dump 文件或明文/哈希数据**。Mimikatz 抓到的 NTLM 哈希通常是 32 位十六进制（`NTDM` 值）。
3. **提取哈希**：从回传流量里（可能 base64 / hex 编码 / 分块传输）还原出 NTLM hash，格式 `用户名:::LMhash:NThash:::`。
4. **解密**：NTLM hash 用 `hashcat -m 1000 <hash> <字典>` 或在线 NTLM 破解库（如 `ntlm.crackstation`）还原明文密码。弱口令可直接 `john --format=nt`。
5. 提交 `flag{明文密码}`。

## 状态

`完整度: 仅题目描述` —— 官方题面明确，附件已落盘，但未检索到公开题解（ZeroPointZero 那篇覆盖 zeroshell/WinFT/sc05 系列，不含 Kiwi）。不臆造哈希与密码。
