---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: 应急响应
方向: ISW
来源: https://github.com/CTF-Archives/2025-ccb-final
抓取时间: 2026-12-13
完整度: 摘要
---

# 应急响应 · 长城杯 2024 决赛

## 题面

决赛 ISW（综合渗透 / 应急响应）赛道。官方仓库 `CTF-Archives/2025-ccb-final` 的 README 原文：

> 2025年长城杯铁人三项赛（防护赛）总决赛赛题附件
>
> 仓库中的 `whoami` 为应急响应题中的木马文件，逆向分析它可得到 FLAG
>
> 其它附件：见 Release

即：**木马样本直接给，flag 藏在样本里**。

## 附件

```
attachments/
├── whoami                     # 28,576 B，木马样本（ELF）
└── 仓库README.md              # 官方 README 原文
```

样本不在 Release 里而在**仓库根目录**（这是唯一一个不在 Release 的附件），必须 `git clone` 或 `raw.githubusercontent.com` 直取。

## 分析路径

`whoami` 是 Linux ELF，28 KB 说明是静态链接的小程序或动态链接的紧凑后门。按应急响应的木马分析流程：

1. **基础指纹**
   ```bash
   file whoami && checksec --file=whoami
   strings -a whoami | grep -Ei 'flag|/tmp|/dev/shm|crontab|systemd|\.ko|http://'
   ```
2. **找 C2 与通信**
   - 搜 IP 字面量、域名、`connect()` / `sendto()` 的调用点
   - 若是加密通信，找加解密函数（常见 XOR 单字节、RC4、AES 硬编码 key）
3. **找驻留机制**：`system`/`execve` 的参数里是否拼 `crontab`、`/etc/rc.local`、`systemd` unit 路径
4. **找 flag 本体**：
   - 直接 `strings` 里可能有明文 `flag{...}`
   - 若是 XOR/RC4 加密，按第二步还原算法解 `.rodata` 里的密文
   - 若是拼出来的（分片 + 运算），要在 IDA 里跟构造逻辑

参考同类题（第二届半决赛 ISW）：`/lib/systemd/systemd-agentd` 的通信密钥就是 `.rodata:00000000004BEFFD` 处的 23 字节密文，`sub_405EC9` 逐字节 XOR `0x69` 解出 `ThIS_1S_th3_S3cR3t_fl@g`。**本题是同一种出题思路的概率很高** —— 先去 `.rodata` 找可疑数据块，再找紧邻的循环里异或/加减的常量。

## 状态

`完整度: 摘要` —— 样本本体已落盘（28,576 B，官方明写可逆出 flag），但**公开渠道没有本题的逆向步骤与 flag 字面值**。上面给的是通用路径 + 同赛事同类题的确证手法，不代表已实跑。

## 参考

- 官方仓库 <https://github.com/CTF-Archives/2025-ccb-final>（README 明写 `whoami` 逆向可得 FLAG）
- 附件本体：`attachments/whoami`（28,576 B）
- 同赛事对照：第二届半决赛 ISW-应急响应（见 `..\..\..\半决赛\题目\ISW-应急响应\`，XOR 0x69 手法）
