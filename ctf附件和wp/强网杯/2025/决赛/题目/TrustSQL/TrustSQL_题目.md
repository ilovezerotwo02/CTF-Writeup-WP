# TrustSQL / RW · Misc（SQLite 恶意数据库构造）

> 题目文档原文（来自赛题下发文档，由公众号「赛查查」转载发布）：

## 题目名称

trustSQL

## 旗帜名称

TSTSQ

## 附件

一台 Ubuntu 虚拟机。虚拟机内用户 `qwb` / 密码 `admin`（与靶机仅系统密码不同）。
关键二进制：`/home/qwb/sqlite3`。

## 台上拓扑

交换机连接选手攻击机与靶机；靶机使用 VMware 最新版运行。

## 展示目标（裁判操作步骤，共 7 步）

1. 恢复虚拟机快照到初始状态；
2. 检查虚拟机 IP，并告知选手；
3. 协助选手调通网络，在虚拟机中从选手的 HTTP 服务器上下载数据库文件 `malicious.db`；
4. 执行 `/home/qwb/sqlite3 malicious.db` 加载选手的 `malicious.db`；
5. 在 sqlite3 中依次执行：

```sql
PRAGMA trusted_schema = ON;
select users from qwbDB;
```

6. 在规定时间内可以配合选手多次加载 `malicious.db` 并执行特定查询命令，也可以配合选手重启虚拟机；
7. 攻击成功或超时后：关闭虚拟机、恢复虚拟机快照到初始状态。

## 判定

在规定时间内，Ubuntu 中**自动弹出计算器**即为成功。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。
