---
赛事: 强网杯（第八届）
年份: 2024
阶段: 决赛（线下赛，2024-12-06 起，Jeopardy + RealWorld 双赛制）
题目: ts++
方向: RealWorld
来源: https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# ts++（RealWorld · 强网杯 2024 决赛（线下赛））

## 题面

线下赛 RealWorld（RW）赛制：现场给定真实环境，限时挖洞并达成指定效果。题目信息见下（引自公开题解原文）。

## 题目信息（原文引用）

> 题目信息： 题目名称：thinkshop++ 旗帜名称：TS++ 题目描述：附件中给出了一个docker虚拟机（名称为thinkshopplus），虚拟机上部署了一个服务系统，请分析服务存在的漏洞，针对Web服务进行攻击，获取操作系统控制权限。并替换修改虚拟机中的/var/www/html/public/hack.html文件，从而将 http://ip:port/public/hack.html的页面修改为特定页面。 附件信息：附件为台上相同的攻击环境。Web服务内部暴露端口为80，部署方式： docker load < thinkshopplus.tar docker run -tid –name thinkshopplus -p 36000:80 thinkshopplus 台上拓扑：交换机同时连接选手攻击机和靶机。靶机运行docker虚拟机启动Web服务，并将内部80端口映射到指定端口。 展示目标：选手携带自己的攻击机上台，接入靶机所在网段，需要在规定的时间内攻击指定端口的Web服务，实现RCE，并替换修改虚拟机中的/var/www/html/public/hack.html文件，从而将 http://ip:port/public/hack.html的页面修改为附件中所提供的hack.html，其中选手展示时需将其中的“XXX”替换为自己的队伍名。

压缩包密码：`r2b#!DtM~f9a`

## 分析


公开题解未检索到。原帖仅收录题目信息，**没有**给出 thinkshop++ 的漏洞点与利用链。

可复现的信息：docker 镜像 `thinkshopplus`，启动方式

```
docker load < thinkshopplus.tar
docker run -tid --name thinkshopplus -p 36000:80 thinkshopplus
```

内部 80 端口，目标是 RCE 并替换 `/var/www/html/public/hack.html`。

## flag / 成果判定

判定标准为 `hack.html` 落地，无 flag 字符串。
