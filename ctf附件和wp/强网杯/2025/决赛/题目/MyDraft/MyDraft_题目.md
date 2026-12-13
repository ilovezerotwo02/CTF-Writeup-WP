# MyDraft / RW · Web（mmark 文件包含读源码 → Flask 调试 PIN 破解 → RCE）

> **注意**：线下赛官方未公开正式题面文本。以下为据公开题解（cycloctane，先知社区 2025-12-30）还原的信息。

## 题目形态

- Real World 方向，下发一台带快照的 Windows 虚拟机。
- 虚拟机内跑 **phpstudy**（nginx 监听 80、php-cgi 监听本地 9000、python 应用监听本地 5000）；nginx 只把请求反代给 python 应用，**php 部分完全没用到**（干扰项）。
- 应用位于 `C:\mydraft`，Flask，入口：

```python
from at import create_app
app = create_app()
app.__module__ = "random_string"
app.run(host='0.0.0.0', port=5000, debug=True)
```

- 源码基本对应开源项目 **ietf-tools/author-tools**（`https://github.com/ietf-tools/author-tools`），diff 后 python 部分几乎一致。
- 附件虚拟机与台上靶机的差异只有两处：`run.py` 里 `app.__module__` 的随机字符串不同、网卡配置不同。

## 目标

拿到靶机 shell / 弹出计算器（RW 判定）。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。
