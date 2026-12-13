---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: OPDD
方向: RealWorld
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# OPDD（RealWorld · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 RealWorld（RW）赛制：现场给定真实环境，限时挖洞并达成指定效果。题目信息见下（引自公开题解原文）。

## 题目信息（原文引用）

> 题目信息： 题目名称：OPDD 旗帜名称：OPDD 题目描述：附件中给出了一个opnsense的虚拟机。初始化过程中set up VLANS 选no，WAN选em0即可。环境和展示区相同但密码不同。请分析并挖掘利用opnsense服务程序的漏洞，实现RCE，并替换修改虚拟机中的/usr/local/www/index.php文件，从而将opnsense的登录页面修改为特定主页。 附件信息：附件为台上相同的环境，但是密码不同。附件中虚拟机系统账密为root/opnsense 台上拓扑：交换机同时连接选手攻击机和靶机。靶机中使用vmware（最新版）开启附件中的虚拟机环境（密码和附件不同），该虚拟机中部署了opnsense。 展示目标：选手携带自己的攻击机上台，需要在规定的时间内攻击web端口的服务程序，实现修改虚拟机中的/usr/local/www/index.php文件，从而将opnsense的登录界面修改为特定页面。需要修改的特定页面详见附件中的index.php，选手展示时需将其中的“XXXXX”替换为自己的队伍名。

压缩包密码：`rp3IU5GfU+^n`

## 分析


公开题解未检索到。原帖仅收录题目信息，**没有**给出 opnsense 的漏洞与利用链。

可复现的信息：初始化时 set up VLANS 选 `no`、WAN 选 `em0`；系统账密 `root` / `opnsense`；
目标是 RCE 并替换 `/usr/local/www/index.php`（把页面里的 `XXXXX` 换成队伍名）。

## flag / 成果判定

判定标准为登录页被改写，无 flag 字符串。
