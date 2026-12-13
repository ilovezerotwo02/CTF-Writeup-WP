# smile / AWDU · Pwn

> **注意**：线下赛官方未公开正式题面文本。以下为据公开题解（山警网络空间安全实验室）还原的信息。

## 运行条件（题解原文）

```python
os.environ['LD_LIBRARY_PATH'] = '../lib'
```

> 这个需要这个才能运行，而且版本不能低于 24

即：靶机 libc 版本不低于 24（glibc 2.24+），运行时要指定 `LD_LIBRARY_PATH=../lib`。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。
