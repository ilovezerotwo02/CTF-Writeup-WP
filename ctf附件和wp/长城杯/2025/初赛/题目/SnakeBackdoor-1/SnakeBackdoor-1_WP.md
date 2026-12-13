---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: SnakeBackdoor-1
方向: 流量分析
来源: chuzoux.top https://chuzoux.top/posts/2025-ccb-ciscn-quals/；cnblogs / Havoc https://www.cnblogs.com/Havoc/articles/19422254；sunnyhmz.top（VMw@r3） https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup；aristore.top https://aristore.top/posts/CISCN2025Quals/；luoy.ing（落樱） https://luoy.ing/posts/ciscn-s19-quals-writeup/；blog.moling.ink（墨凌） https://blog.moling.ink/articles/2025-ccb-ciscn/；moyuin.top https://moyuin.top/blog/
抓取时间: 2026-12-13
完整度: 完整
---

# SnakeBackdoor-1 流量分析 Writeup

## 题面

> 近期发现公司网络出口出现了异常的通信，现需要通过分析出口流量包，对失陷服务器进行定位。现在需要你从网络攻击数据包中找出漏洞攻击的会话，分析会话编写exp或数据包重放，查找服务器上安装的后门木马，然后分析木马外联地址和通信密钥以及木马启动项位置。
> 攻击者爆破成功的后台密码是什么？，结果提交形式：flag{xxxxxxxxx}

## 公开题解

### 来源：chuzoux.top

> 原文：https://chuzoux.top/posts/2025-ccb-ciscn-quals/

### SnakeBackdoor-1 | 1435[#](#snakebackdoor-1--1435)

> 近期发现公司网络出口出现了异常的通信，现需要通过分析出口流量包，对失陷服务器进行定位。现在需要你从网络攻击数据包中找出漏洞攻击的会话，分析会话编写exp或数据包重放，查找服务器上安装的后门木马，然后分析木马外联地址和通信密钥以及木马启动项位置。 攻击者爆破成功的后台密码是什么？，结果提交形式：flag{xxxxxxxxx}

#### 第一步：找到相关流量包[#](#第一步找到相关流量包)

![image](https://chuzoux.top/_astro/2025-CCB-CISCN-Quals.ClmERjLg.png)

找到http协议中 含有password字段的流量包
我们不难发现 攻击者使用字典暴力破解密码 只需要找到登录成功的流量包即可

#### 第二部：找到登录成功特征[#](#第二部找到登录成功特征)

![image](https://chuzoux.top/_astro/2025-CCB-CISCN-Quals-1.Ujjyr5Bb.png)

如图中的对/admin目录的访问可知此时已经登录成功并进行操作
于是我们在此寻找登录成功的发包即可

#### 第三步：找到登录成功的发包[#](#第三步找到登录成功的发包)

![image](https://chuzoux.top/_astro/2025-CCB-CISCN-Quals-2.C9dAVmKR.png)

我们可以得知 此处登录成功后 黑客被重定向到/admin/panel 下
分解post请求数据包即可获得密码

![image](https://chuzoux.top/_astro/2025-CCB-CISCN-Quals-3.TMT7te-x.png)

Form item: “password” = “zxcvbnm123”

```
1flag{zxcvbnm123}
```

### 来源：cnblogs / Havoc

> 原文：https://www.cnblogs.com/Havoc/articles/19422254

## *SnakeBackdoor-1*

> 近期发现公司网络出口出现了异常的通信，现需要通过分析出口流量包，对失陷服务器进行定位。现在需要你从网络攻击数据包中找出漏洞攻击的会话，分析会话编写exp或数据包重放，查找服务器上安装的后门木马，然后分析木马外联地址和通信密钥以及木马启动项位置。 攻击者爆破成功的后台密码是什么？

过滤出http流量，发现`/admin/login`之后`302`就到`/admin/panel`了
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260107180652318-1959024723.png)
追踪流，成功发现密码
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260107180933154-961782826.png)

```
flag{zxcvbnm123}
```

### 来源：sunnyhmz.top（VMw@r3）

> 原文：https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup

## SnakeBackdoor-1

可以看到流量包从No.26042到No.28201一直在爆破密码。根据No.28402发生重定向到/admin/panel可知No.28397最后一次爆破成功，后台密码为zxcvbnm123

![长城杯初赛 Write Up图2.png](https://sunnyhmz.top/upload/%E9%95%BF%E5%9F%8E%E6%9D%AF%E5%88%9D%E8%B5%9B%20Write%20Up%E5%9B%BE2.png)

FLAG：flag{zxcvbnm123}

### 来源：aristore.top

> 原文：https://aristore.top/posts/CISCN2025Quals/

## SnakeBackdoor-1

### Challenge

> 攻击者爆破成功的后台密码是什么？，结果提交形式：flag{xxxxxxxxx}

### Solution

![CISCN2025Quals-1](https://aristore.top/images/loading.svg)

筛选 http 流量，倒着看，找到最后一条 `/admin/login` 的流量，302 跳转了说明密码正确了

### FLAG

flag

```
🚩flag{zxcvbnm123}
```

### 来源：luoy.ing（落樱）

> 原文：https://luoy.ing/posts/ciscn-s19-quals-writeup/

## [流量分析] SnakeBackdoor-1

直接找最后一个登录请求，Which 响应码是 302 也不是之前的 200，便有密码：

![Screenshot-20251228171913](https://luoy.ing/assets/DfGSXFM2_mqqVe.webp)

### 来源：blog.moling.ink（墨凌）

> 原文：https://blog.moling.ink/articles/2025-ccb-ciscn/

### SnakeBackdoor-1

过滤 http 找到最后一个 `/admin/login`

![image](https://blog.moling.ink/articles/2025-ccb-ciscn/2025-ccb-ciscn_09.png)

### 来源：moyuin.top

> 原文：https://moyuin.top/blog/

### SnackBackdoor-1

![image](https://moyuin.top/images/%E9%95%BF%E5%9F%8E%E6%9D%AF/snack-backdoor-1.png)
使用wireshark打开过滤http流量，发现攻击者通过爆破尝试登录，根据返回的报文长度容易找到此正确的包，并且后面服务端返回302，登录成功，得到密码。

