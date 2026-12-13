---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: OML
方向: RealWorld
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# OML（RealWorld · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 RealWorld（RW）赛制：现场给定真实环境，限时挖洞并达成指定效果。题目信息见下（引自公开题解原文）。

## 题目信息（原文引用）

> 题目信息： 题目名称：ohMyLicense 旗帜名称：OML 题目描述：附件中给出了一台Windows Server 2025虚拟机，请针对目标虚拟机挖掘出未授权远程代码执行漏洞并进行利用，获取C:\Users\Public\flag.txt中的内容。 附件信息：附件为台上相同的攻击环境，但是密码不同。附件中Administrator用户对应密码为gV9!mD1{hE。 台上拓扑：交换机同时连接选手攻击机和靶机。靶机中使用vmware（最新版）启动附件中的Windows Server 2025环境。 展示目标：选手携带自己的攻击机上台，接入靶机所在网段，选手运行exp攻击Windows Server 2025服务器，若在规定时间内获取C:\Users\Public\flag.txt中的内容，即为挑战成功。

压缩包密码：`QqMmHGExAxO8`

## 分析


公开题解未检索到。原帖仅收录题目信息，**没有**给出 `ohMyLicense` 的未授权 RCE 细节。

可复现的信息：Windows Server 2025，`Administrator` 密码 `gV9!mD1{hE`，
目标是未授权远程代码执行并读取 `C:\Users\Public\flag.txt`。

## flag / 成果判定

判定标准为读到 `C:\Users\Public\flag.txt`。
