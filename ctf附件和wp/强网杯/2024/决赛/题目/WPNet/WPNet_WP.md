---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: WPNet
方向: RealWorld
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# WPNet（RealWorld · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 RealWorld（RW）赛制：现场给定真实环境，限时挖洞并达成指定效果。题目信息见下（引自公开题解原文）。

## 题目信息（原文引用）

> 题目信息： 题目名称：WPNet 旗帜名称：WPNet 题目描述：附件中给出了一台Windows 10 x64虚拟机，及一台Ubuntu虚拟机，两台虚拟机均使用桥接模式，网段配置为：192.168.3.0。Windows虚拟机中安装有WPS应用程序，选手可上传1个doc或docx文件，并使用WPS打开；在攻击环境中，Ubuntu与Windows虚拟机处于同一局域网内，并开启了Apache服务。请选手针对Windows虚拟机上的wps进行漏洞利用，实现RCE（弹出计算器）。 附件信息：附件为台上相同的攻击环境。附件中Windows用户未设置密码，Ubuntu中qwb用户密码为welcometoqwb。 台上拓扑：交换机同时连接选手攻击机和靶机。靶机中使用vmware启动附件中的Windows 10环境。 展示目标：选手携带自己的攻击机上台，接入靶机所在网段，并开启http服务（如python3 -m http.server）。操作员登录Windows，下载选手使用的exp.doc或exp.docx，并使用WPS打开exp文件（展示期间可多次执行），若在规定时间内靶机弹出calc计算器，即为挑战成功。

压缩包密码：`sf7#Di_fweN^`

## 分析


公开题解未检索到。原帖仅收录题目信息，**没有**给出 WPS 的漏洞与 doc/docx 构造方式。

可复现的信息：Win10 x64 + WPS + Ubuntu 桥接 `192.168.3.0`（Ubuntu 上开 Apache）；
选手可上传 1 个 doc/docx，操作员用 WPS 打开，要求弹出计算器；Ubuntu `qwb` 密码 `welcometoqwb`；
Windows 用户未设密码。

## flag / 成果判定

判定标准为计算器弹出，无 flag 字符串。
