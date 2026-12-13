---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: SnakeBackdoor-2
方向: 流量分析
来源: chuzoux.top https://chuzoux.top/posts/2025-ccb-ciscn-quals/；cnblogs / Havoc https://www.cnblogs.com/Havoc/articles/19422254；sunnyhmz.top（VMw@r3） https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup；aristore.top https://aristore.top/posts/CISCN2025Quals/；luoy.ing（落樱） https://luoy.ing/posts/ciscn-s19-quals-writeup/；blog.moling.ink（墨凌） https://blog.moling.ink/articles/2025-ccb-ciscn/；moyuin.top https://moyuin.top/blog/
抓取时间: 2026-12-13
完整度: 完整
---

# SnakeBackdoor-2 流量分析 Writeup

## 题面

> 攻击者通过漏洞利用获取Flask应用的 `SECRET_KEY` 是什么，结果提交形式：flag{xxxxxxxxxx}

## 公开题解

### 来源：chuzoux.top

> 原文：https://chuzoux.top/posts/2025-ccb-ciscn-quals/

### SnakeBackdoor-2 | 1314[#](#snakebackdoor-2--1314)

> 攻击者通过漏洞利用获取Flask应用的 `SECRET_KEY` 是什么，结果提交形式：flag{xxxxxxxxxx}

#### 第一步：定位到相关数据包[#](#第一步定位到相关数据包)

直接对http协议数据包进行检索 搜索SECRET\_KEY字段
找到唯一数据包No.28825

#### 第二步：分解数据包[#](#第二步分解数据包)

![image](https://chuzoux.top/_astro/2025-CCB-CISCN-Quals-4.BkAbF3j2.png)

```
1<div style="padding:1rem;border:1px solid #ddd">&lt;Config {&#39;DEBUG&#39;: True, &#39;TESTING&#39;: False, &#39;PROPAGATE_EXCEPTIONS&#39;: None, &#39;SECRET_KEY&#39;: &#39;c6242af0-6891-4510-8432-e1cdf051f160&#39;, &#39;SECRET_KEY_FALLBACKS&#39;: None, &#39;PERMANENT_SESSION_LIFETIME&#39;: datetime.timedelta(days=31), &#39;USE_X_SENDFILE&#39;: False, &#39;TRUSTED_HOSTS&#39;: None, &#39;SERVER_NAME&#39;: None, &#39;APPLICATION_ROOT&#39;: &#39;/&#39;, &#39;SESSION_COOKIE_NAME&#39;: &#39;session&#39;, &#39;SESSION_COOKIE_DOMAIN&#39;: None, &#39;SESSION_COOKIE_PATH&#39;: None, &#39;SESSION_COOKIE_HTTPONLY&#39;: True, &#39;SESSION_COOKIE_SECURE&#39;: False, &#39;SESSION_COOKIE_PARTITIONED&#39;: False, &#39;SESSION_COOKIE_SAMESITE&#39;: None, &#39;SESSION_REFRESH_EACH_REQUEST&#39;: True, &#39;MAX_CONTENT_LENGTH&#39;: None, &#39;MAX_FORM_MEMORY_SIZE&#39;: 500000, &#39;MAX_FORM_PARTS&#39;: 1000, &#39;SEND_FILE_MAX_AGE_DEFAULT&#39;: None, &#39;TRAP_BAD_REQUEST_ERRORS&#39;: None, &#39;TRAP_HTTP_EXCEPTIONS&#39;: False, &#39;EXPLAIN_TEMPLATE_LOADING&#39;: False, &#39;PREFERRED_URL_SCHEME&#39;: &#39;http&#39;, &#39;TEMPLATES_AUTO_RELOAD&#39;: None, &#39;MAX_COOKIE_SIZE&#39;: 4093, &#39;PROVIDE_AUTOMATIC_OPTIONS&#39;: True}&gt;</div>
```

得到SECRET\_KEY：c6242af0-6891-4510-8432-e1cdf051f160

flag{c6242af0-6891-4510-8432-e1cdf051f160}

### 来源：cnblogs / Havoc

> 原文：https://www.cnblogs.com/Havoc/articles/19422254

## *SnakeBackdoor-2*

> 攻击者通过漏洞利用获取Flask应用的`SECRET_KEY`是什么

首先攻击者通过漏洞利用**获取**，所以大概率是`POST`请求
我们过滤出POST请求，然后再搜索一下`SECRET_KEY`关键字，锁定流量包
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260107182045506-773036725.png)
然后追踪流,成功找到flag
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260107182226721-1844495920.png)

```
flag{c6242af0-6891-4510-8432-e1cdf051f160}
```

### 来源：sunnyhmz.top（VMw@r3）

> 原文：https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup

## SnakeBackdoor-2

### 过滤器筛选

**http contains "SECRET\_KEY"** 找到唯一包体，追踪http流，查找SECRET\_KEY，在一堆html中找到SECRET\_KEY的值：'SECRET\_KEY': 'c6242af0-6891-4510-8432-e1cdf051

![长城杯初赛 Write Up图3.png](https://sunnyhmz.top/upload/%E9%95%BF%E5%9F%8E%E6%9D%AF%E5%88%9D%E8%B5%9B%20Write%20Up%E5%9B%BE3.png)

### 来源：aristore.top

> 原文：https://aristore.top/posts/CISCN2025Quals/

## SnakeBackdoor-2

### Challenge

> 攻击者通过漏洞利用获取Flask应用的 `SECRET_KEY` 是什么，结果提交形式：flag{xxxxxxxxxx}

### Solution

![CISCN2025Quals-2](https://aristore.top/images/loading.svg)

直接搜索 `SECRET_KEY`

### FLAG

flag

```
🚩flag{c6242af0-6891-4510-8432-e1cdf051f160}
```

### 来源：luoy.ing（落樱）

> 原文：https://luoy.ing/posts/ciscn-s19-quals-writeup/

## [流量分析] SnakeBackdoor-2

直接搜 `http contains "SECRET_KEY"`，找到请求：

![Screenshot-20251228172120](https://luoy.ing/assets/CCamPw5t_1A6pMS.webp)

### 来源：blog.moling.ink（墨凌）

> 原文：https://blog.moling.ink/articles/2025-ccb-ciscn/

### SnakeBackdoor-2

跟到攻击者的模板注入

![image](https://blog.moling.ink/articles/2025-ccb-ciscn/2025-ccb-ciscn_10.png)

### 来源：moyuin.top

> 原文：https://moyuin.top/blog/

### SnackBackdoor-2

![image](https://moyuin.top/images/%E9%95%BF%E5%9F%8E%E6%9D%AF/snack-backdoor-2.png)
使用流量分析工具查找SECRET\_KEY，成功找到。

---

