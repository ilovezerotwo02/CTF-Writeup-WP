---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: dedecms
方向: Web安全
来源: c1oudfl0w0.github.io https://c1oudfl0w0.github.io/blog/2025/12/28/CISCN-CCB2025/；cnblogs / Havoc https://www.cnblogs.com/Havoc/articles/19422254
抓取时间: 2026-12-13
完整度: 完整
---

# dedecms Web安全 Writeup

## 题面

> 无描述

## 公开题解

### 来源：c1oudfl0w0.github.io

> 原文：https://c1oudfl0w0.github.io/blog/2025/12/28/CISCN-CCB2025/

# dedecms

前台注册一个前台账户发现有一个 Aa123456789 的账户，尝试登录发现是管理员账户

Aa123456789:Aa123456789 登录后台

![image](https://c1oudfl0w0.github.io/blog/2025/12/28/CISCN-CCB2025/IMG-20251230015735247.png)

进入后台，核心-普通文章-添加文档-缩略图处可以上传文件，直接传个图片马改 php 后缀上去

![image](https://c1oudfl0w0.github.io/blog/2025/12/28/CISCN-CCB2025/IMG-20251228114509974.png)

然后就 getshell 了

---

### 来源：cnblogs / Havoc

> 原文：https://www.cnblogs.com/Havoc/articles/19422254

## *dedecms*

随便注册一个账户后，在欢迎新朋友那里发现可以用户`Aa123456789`
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260106173339234-1516716175.png)
然后找到后台管理地址`/dede/index.php`
弱口令获得`Aa123456789`的密码也是`Aa123456789`
然后在内容管理找到普通文章点击添加发布文章，在缩略图这里上传一句话图片马，抓包改成`.php`后缀即可
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260106173543555-781814455.png)
找到上传文件的位置，蚁剑连接即可
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260106173812013-890488092.png)

