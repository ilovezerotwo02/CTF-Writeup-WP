---
赛事: 强网杯（第九届）
年份: 2025
阶段: 决赛
题目: TrustSQL
方向: Misc
来源: https://cn-sec.com/archives/4797364.html, https://cn-sec.com/archives/4720078.html, https://xia0ji233.pro/2025/11/26/qwb2025_final/, https://nvme0n1p.dev/posts/2025-qwb-final
抓取时间: 2026-12-13
完整度: 完整
---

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

## 分析

### 1. 攻击面：`trusted_schema = ON` + 恶意 db

SQLite 的 `trusted_schema` 打开后，schema 里定义的**视图 / 触发器 / 生成列 / 索引表达式**会被当作可信代码执行，其中的函数调用不受 `SQLITE_DBCONFIG_TRUSTED_SCHEMA` 限制。攻击者只要构造一个 db 文件，让「被允许的那条查询」在解析视图时调用到危险函数即可。

### 2. 逆向定位：注册的 `edit()` 函数

公开题解（山警网络空间安全实验室）给出的逆向结论：

- 链末漏洞函数 `sub_212A0`，里面有：

```c
command = (const char *)sub_A5610((unsigned int)"%s \"%s\"", env_1, (_DWORD)filename, ...);
if (command) {
    v25 = system(command);          // ← 命令注入点
    p_sub_54D00(command_1);
    ...
}
```

  即 `system(command)`，`command` 由 `"%s "%s""` 拼成：参数 1 是 `env_1`（来自 `VISUAL` 环境变量），参数 2 是临时文件名。

- 倒二层 `sub_3E7B0` 里调用 `sub_99380(*a1, "edit", 1|2, 1, ...)` 把 `edit` 注册成 SQL 函数。
- `sub_3E500` 是探测文件类型、返回 1/2/3 的函数；返回 **3** 时走 `sqlite3_deserialize` 路径。

调试断点（`b *$rebase(0x...)`）：`0x3E7B0`、`0x212A0`、`0x2146D`（`system`）、`0x3EB94` / `0x3EBD2`。

### 3. 一句话打通

因为只允许执行 `select users from qwbDB;`，所以不能直接调 `edit()`。做法是**先建一个视图**，让视图的定义里带上 `edit(...)` 调用，使 `select users from qwbDB` 在展开视图时触发：

```sql
select edit('gnome-calculator;','gnome-calculator;');
```

在 `trusted_schema = ON` 下，视图内表达式会被求值，`edit()` 的第二个参数进入 `"%s "%s""` 模板的 `%s`，分号让它成为一条独立命令 `gnome-calculator`，从而弹出计算器。

## 利用步骤

1. 在本地 sqlite3（同版本）中建库，建一个视图，视图定义里写入 `edit('gnome-calculator;', 'gnome-calculator;')`。
2. 把 `malicious.db` 放到选手 HTTP 服务器上。
3. 靶机 `sqlite3 malicious.db` 加载，裁判执行 `PRAGMA trusted_schema = ON; select users from qwbDB;`。
4. `select users from qwbDB` 解析视图 → 调用 `edit()` → `system("gnome-calculator; "tempXXX"")` → 计算器弹出。

## 脚本

- `make_db.sql`：构造恶意视图的 SQL
- `exp.py`：一键生成 `malicious.db` 并起 HTTP 服务

## flag

> Real World 题，判定标准是靶机弹出计算器，无 CTF flag。

## 备注

- 题目文档原文见 https://cn-sec.com/archives/4797364.html （公众号「赛查查」转载，含完整 7 步裁判流程）。
- 逆向与利用细节见 https://cn-sec.com/archives/4720078.html （公众号「山警网络空间安全实验室」）。
- xia0ji233 的写法：`select edit('gnome-calculator;','gnome-calculator;');`，并说明「因只允许特定查询故建视图触发」；溴化锂评价「依旧 codex，秒了……这真是 realworld？出成 ctf 吧」。
- 本题线下赛未进入分值榜前 5。
