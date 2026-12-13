---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 半决赛
题目: ISW-应急响应
方向: ISW
来源: https://www.cnblogs.com/r-b-p/p/18778871、https://tryhackmyoffsecbox.github.io/Target-Machines-WriteUp/blog/2025CCB&CISCN-Semis-ISW、https://sakuraraindrop.github.io/2025/04/30/长城杯半决赛-应急响应+玄机-linux后门应急、https://www.cnblogs.com/Yolololo/p/18789478
抓取时间: 2026-12-13
完整度: 完整
---

# ISW 应急响应 · 长城杯 2024 半决赛

## 题面

下半场 ISW（综合渗透 / 应急响应）环节的应急响应题。原文题面（逐字）：

> 小路是一名网络安全网管，据反映发现公司主机上有异常外联信息，据回忆前段时间执行过某些更新脚本（已删除），现在需要协助小路同学进行网络安全应急响应分析，查找木马，进一步分析，寻找攻击源头，获取攻击者主机权限获取 flag 文件。（入口主机请通过 ssh 进行登录，登录口令为：ubuntu/admin_123456，如需 root 权限请使用 sudo；附件第一层解压密码：5e9c5e0370a9c29816b44dfbe2ae5a8d，第二层解压密码：81c7e0d7a82ee016e304fb847c31e497）。
>
> 请根据以下问题进行提交：
> 题目1：找出主机上木马回连的主控端服务器 IP 地址[不定时(3~5 分钟)周期性]，并以 flag{MD5} 形式提交，其中 MD5 加密目标的原始字符串格式 IP:port。
> 题目2：找出主机上驻留的远控木马文件本体，计算该文件的 MD5，结果提交形式：flag{md5}
> 题目3：找出主机上加载远控木马的持久化程序（下载者），其功能为下载并执行远控木马，计算该文件的 MD5，结果提交形式：flag{MD5}。
> 题目4：查找题目3中持久化程序（下载者）的植入痕迹，计算持久化程序植入时的原始名称 MD5（仅计算文件名称字符串 MD5），并提交对应 flag{MD5}。
> 题目5：分析题目2中找到的远控木马，获取木马通信加密密钥，结果提交形式：flag{通信加密密钥}。
> 题目6：分析题目3中持久化程序（下载者），找到攻击者分发远控木马使用的服务器，并获取该服务器权限，找到 flag，结果提交形式：flag{xxxx}。tips：压缩包密码最后一位为 `.`
> 题目7：获取题目2中找到的远控木马的主控端服务器权限，查找 flag 文件，结果提交形式：flag{xxxx}

## 附件

赛方下发虚拟机镜像（未公开分发）：

- 入口主机 SSH：`ubuntu / admin_123456`（`sudo` 可提权）
- 附件第一层解压密码：`5e9c5e0370a9c29816b44dfbe2ae5a8d`
- 附件第二层解压密码：`81c7e0d7a82ee016e304fb847c31e497`

镜像本体是一份 **Linux dd 磁盘镜像**（不是内存镜像 —— 只看文件名容易误判）。用 R-Studio / 火眼挂载即可读取文件系统。

## 分析

### 环境拓扑

`ifconfig` 可见两块网卡：

- `169.254.x.x` —— 选手接入通道（题目给的连接网段）
- `eth1 = 192.168.57.210` —— 业务内网网卡

真正的 C2 流量走 `eth1`，`169` 网段上没有东西。

### 关键文件布局

| 路径 | 角色 |
|---|---|
| `/lib/systemd/systemd-agentd` | 远控木马本体（伪装成 systemd 组件） |
| `system-upgrade.ko` | 持久化程序（下载者），加载后拉起 agentd |
| `~/1.txt` | 桌面残留文件，记录 `wget` 记录 |
| `~/.bash_history` | 含 `ping 192.168.57.203` |
| `~/.viminfo` | 泄露 `/lib/systemd/systemd-agentd` 路径 |

### 木马通信协议还原（题 5）

IDA 载入 `systemd-agentd` 后，`start()` → 子函数 `sub_40641D` 是通信核心。从 `sub_40641D` 的交叉引用往回追：

```
unk_4BEFFD  ->  off_6EB168
            ->  sub_405EC9+E
            ->  sub_405EC9+2E
            ->  sub_406339+1A
            ->  sub_40641D+88
```

`sub_405EC9` 就是解密函数：

```c
_BYTE *sub_405EC9()
{
    _BYTE *result;
    _BYTE *v1;
    __int64 i;

    result = (_BYTE *)sub_42C200(24LL);   // malloc(24)
    v1 = off_6EB168;
    for (i = 0LL; i != 23; ++i)
        result[i] = v1[i] ^ 0x69;         // 单字节 XOR 0x69
    off_6EB168 = result;
    return result;
}
```

即**硬编码 XOR 0x69**（不是标准算法，是逐字节异或常量）。

密文数据在 `.rodata:00000000004BEFFD`（`unk_4BEFFD`），共 23 字节：

```python
unk = [0x3D, 0x01, 0x20, 0x3A, 0x36, 0x58, 0x3A, 0x36,
       0x1D, 0x01, 0x5A, 0x36, 0x3A, 0x5A, 0x0A, 0x3B,
       0x5A, 0x1D, 0x36, 0x0F, 0x05, 0x29, 0x0E]
print(''.join(chr(b ^ 0x69) for b in unk))
# -> ThIS_1S_th3_S3cR3t_fl@g
```

### 反取证痕迹

题目说「更新脚本已删除」，但残留链条完整：

1. `~/.viminfo` —— vim 编辑历史里留着 `/lib/systemd/systemd-agentd` 的完整路径
2. `~/.bash_history` —— `ping 192.168.57.203` 直接暴露攻击者网段
3. `~/1.txt` —— `wget` 记录里的原始文件名 `.system_upgrade`
4. `/lib/systemd/systemd-agentd` 自身 —— 火眼全盘搜字符串 `192.168.57.203` 同样命中

## 解题步骤

### 题目 1：主控端 IP:port

```bash
ssh ubuntu@<target>            # admin_123456
ifconfig                       # 确认 eth1 = 192.168.57.210
cat ~/.bash_history            # 发现 ping 192.168.57.203
sudo tcpdump -i eth1 -w 1.pcap # 抓 3~5 分钟周期性外联
```

wireshark 打开 `1.pcap`，按 `tcp.flags.syn==1 && tcp.flags.ack==0` 过滤，周期性 SYN 的目标是 `192.168.57.203:4948`。

```
md5("192.168.57.203:4948") = 59110f555b5e5cd0a8713a447b082d63
```

### 题目 2：木马本体 MD5

`~/.viminfo` 给出路径 → `/lib/systemd/systemd-agentd`

```bash
md5sum /lib/systemd/systemd-agentd
# bccad26b665ca175cd02aca2903d8b1e
```

交叉验证：火眼全盘搜字符串 `192.168.57.203`，同一文件命中；逆向可见明确的驻留（持久化）逻辑。

### 题目 3：持久化下载者 MD5

交叉引用 `/lib/systemd/systemd-agentd`，发现它的功能之一是「下载并执行反向代理」，对应的加载者是内核模块 `system-upgrade.ko`：

```bash
md5sum system-upgrade.ko
# 78edba7cbd107eb6e3d2f90f5eca734e
```

### 题目 4：植入原始文件名 MD5

`~/1.txt` 里 `wget` 下载的文件原始名为 `.system_upgrade`（注意前导点，隐藏文件）：

```
md5(".system_upgrade") = 9729aaace6c83b11b17b6bc3b340d00b
```

### 题目 5：通信加密密钥

按上文 `sub_405EC9` 的 XOR 0x69 解密 `unk_4BEFFD` 的 23 字节 → `ThIS_1S_th3_S3cR3t_fl@g`

### 题目 6 / 7：getshell 分发服务器与主控端

需要能访问内网 `192.168.57.0/24`。做不出的常见原因是**没挂代理**进内网，只能停在静态分析。原题 tips 提示「压缩包密码最后一位为 `.`」，说明分发服务器上有进一步的材料包。

## Flag

| 题号 | 内容 | Flag |
|---|---|---|
| 题目1 | 主控端 IP:port 的 MD5 | `flag{59110f555b5e5cd0a8713a447b082d63}` |
| 题目2 | 远控木马本体 MD5 | `flag{bccad26b665ca175cd02aca2903d8b1e}` |
| 题目3 | 持久化下载者 .ko MD5 | `flag{78edba7cbd107eb6e3d2f90f5eca734e}` |
| 题目4 | 植入原始文件名 MD5 | `flag{9729aaace6c83b11b17b6bc3b340d00b}` |
| 题目5 | 通信加密密钥 | `flag{ThIS_1S_th3_S3cR3t_fl@g}` |
| 题目6 | 分发服务器 getshell | 未获取（需内网环境） |
| 题目7 | 主控端服务器 getshell | 未获取（需内网环境） |

> 大小写说明：部分公开 WP 把 flag 的 hex 写成大写（`flag{59110F555B5E5CD0A8713A447B082D63}`），平台大小写不敏感，此处统一记小写。题目 5 的字符串含 `@`，逐字为 `ThIS_1S_th3_S3cR3t_fl@g`。

## 参考

- rbp《第二届长城杯ciscn半决赛awdp pwn以及应急响应wp》 <https://www.cnblogs.com/r-b-p/p/18778871>（2025-03-18，赛区第四）
- 《2025 长城杯 & 国赛 半决赛 ISW》 <https://tryhackmyoffsecbox.github.io/Target-Machines-WriteUp/blog/2025CCB&CISCN-Semis-ISW>（2025-03-16，题 1~5 完整，含 `sub_405EC9` 反编译与 XOR 0x69 解密脚本）
- 落雨 saKura《长城杯半决赛-应急响应+玄机-linux后门应急》 <https://sakuraraindrop.github.io/2025/04/30/长城杯半决赛-应急响应+玄机-linux后门应急>（2025-04-30，题 1~5 另一条路径，另含玄机 linux 后门 11 问）
- Yololololo《2025长城杯国赛半决赛 应急响应》 <https://www.cnblogs.com/Yolololo/p/18789478>（2025-03-19，R-Studio 加载镜像取证视角）
