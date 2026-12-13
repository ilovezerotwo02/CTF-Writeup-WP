---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: 日志系统
方向: Web
来源: https://blog.wm-team.cn/index.php/archives/87/
抓取时间: 2026-12-13
完整度: 摘要
---

# 日志系统 / Web

## 题面
> 日志系统，找不到 flag 可以想一下是否是权限不够，本题 wp 要求必须附上队伍的 flag 路径，否则会要求重新提交 wp
> [新增提示：api.php 源代码]

题目专门强调「权限不够」，并且要求 WP 附上队伍实际拿到的 flag 路径 —— 说明 flag 不在常规位置。

## 分析（W&M）

### 1. 写文件：正则缺陷 + PHP 宽容解析
`api.php` 的日志写入逻辑存在**过滤正则不严**的问题（源码 2,046 字节，附件已落地），配合 **PHP 对文件名的宽容解析**，可以把内容写到

```
/upload/2025101.php
```

这一落点。关键技术点：`2025101` 这种看似是「日期」的名字，PHP 会把它解析成 `.php`（因为 `2025101` 后面的部分被当成扩展名的前导），从而绕过「扩展名不能是 php」的检查。

### 2. 横向：jboss-4.2.3 remoting
拿到 php 落点后，从这台机器向内网打：目标是 **JBoss 4.2.3 的 remoting 接口**（默认 `8080`，`/invoker/EJBInvokerServlet` 或 `/invoker/JMXInvokerServlet`），用公开的 `jboss-4.2.3` 反序列化利用链（ysoserial 的 `JBossInterceptors1` 或 `CommonsCollections` 系列）拿内网机器的 shell。

### 3. flag 在奇怪路径
最终 flag 位于：
```
/etc/ibdcjdajij/.../fl444444g
```
（W&M 只写到这个层级，路径中间目录是随机串；「fl444444g」是故意改名的 flag 文件名。）

这解释了题面「权限不够」——`/etc` 下的目录需要 root 或者特定组的权限才能读，所以打下来之后还要提权/找对用户。

## 脚本
无完整脚本（W&M 只写了流程与落点）。

## flag
公开题解未给出 flag 明文与完整路径（题面要求提交时附上路径）。

## 备注
- 本题的「权限不够」提示很有价值：不是文件不存在，而是**当前用户读不到**。
- 落点 `/upload/2025101.php` 的「PHP 宽容解析」细节是这题最巧妙的地方：`2025101` 被 PHP 当作合法文件名，`ext` 部分被宽容处理。
- sakuraraindrop 的 WP 里本题只给了一个公众号链接 `https://mp.weixin.qq.com/s/oHrFdG0vvHKNlWguUWVXAA`，未写正文。
- 官方 api.php 原件 URL：`https://ichunqiu-fujian.oss-cn-beijing.aliyuncs.com/ba5ab86a661f0c8904d5bd2d6732cbd4/api.php`
