---
赛事: 强网杯（第九届）
年份: 2025
阶段: 决赛
题目: smile
方向: Pwn
来源: https://cn-sec.com/archives/4720078.html, https://nvme0n1p.dev/posts/2025-qwb-final
抓取时间: 2026-12-13
完整度: 摘要
---

# smile / AWDU · Pwn

> **注意**：线下赛官方未公开正式题面文本。以下为据公开题解（山警网络空间安全实验室）还原的信息。

## 运行条件（题解原文）

```python
os.environ['LD_LIBRARY_PATH'] = '../lib'
```

> 这个需要这个才能运行，而且版本不能低于 24

即：靶机 libc 版本不低于 24（glibc 2.24+），运行时要指定 `LD_LIBRARY_PATH=../lib`。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。

## 分析

题目里存在后门。根据公开题解，触发方式是在交互中输入：

```
ADD
.  /flag
```

注意 `.` 与 `/flag` 之间是**三个空格**。

这条 `ADD` 后门把输入当作 shell 命令拼接执行，`. /flag` 相当于在当前 shell 中 source `/flag` 文件，文件里的内容会被当作命令执行/输出。

## 利用步骤

1. 设置 `LD_LIBRARY_PATH=../lib`（本地复现），远程直接连。
2. 进入菜单后选择添加功能（`ADD`）。
3. 输入 `.  /flag`（`.` + 三个空格 + `/flag`）。
4. 回显中出现 flag。

## 脚本

`exp.py`（交互骨架，后门触发已给出）。

## flag

> 线下赛题，公开题解未贴出 flag 原文。

## 备注

- 出处：https://cn-sec.com/archives/4720078.html （公众号「山警网络空间安全实验室」《强网杯S9 线下赛 RealWorld TrustSQL & AWDU Pwn 题解》）。
- 该文作者提到此题「有个 i+2，需要控制一下缩进」——即输入行前导字符的排布会影响后门匹配，`ADD` 后续行的缩进需要留意。
- 溴化锂的 WP（https://nvme0n1p.dev/posts/2025-qwb-final）也记录了同一后门：「后门 `ADD` + `. /flag`（三个空格）」。
