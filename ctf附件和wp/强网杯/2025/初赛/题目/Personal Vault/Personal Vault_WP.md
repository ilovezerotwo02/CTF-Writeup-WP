---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: Personal Vault
方向: Misc
来源: https://blog.wm-team.cn/index.php/archives/87/, https://cn-sec.com/archives/4597026.html
抓取时间: 2026-12-13
完整度: 摘要
---

# Personal Vault / Misc

## 题面
> My friend created a vault for each process, unfortunately we haven't contacted for years, and this vault thing crashed my pc when I tried checking other's secret? Please help me with this

Windows 内存/内核取证题：朋友的「每个进程一个 vault」的程序，看别人的 secret 时把自己电脑搞崩了。

## 分析（来自 W&M 战队 WP）

W&M 用 Windbg 打开转储，定位到出问题的驱动进程 `personalVaultKernel.sys`，栈上出现三帧同源调用：

```
\Users\a\Desktop\aPersonalVault.exe
  0xc58d5517adb0
  0xc58d5516f870
  0xc58d5443fa30
```

加密后的数据通过 mailslot 传递，dump 里能看到两个 mailslot 名：

```
\mailslot_e60a23e2      0xcd80bca8a860
\mailslot_1359e83       0xc58d5518cba0
```

即：用户态程序把 secret 交给内核驱动，通过 mailslot 与另一个进程通信；题目暗示「a vault for each process」，跨进程读取时触发崩溃。

## 非预期解（W&M 实际操作）

W&M 直接给出结论：**用 FileLocator Pro 全盘搜索 `flag{`** 就能命中——flag 以 **UTF-16** 文本形式存在于内存镜像/转储文件里，因此在 010 Editor 里按 ASCII 搜 `flag{` 搜不到，必须按 Unicode/UTF-16 搜索。

## 解题步骤（非预期解，可复现）
1. 取得附件里的内存/崩溃转储文件。
2. 用 FileLocator Pro（或 `strings -el`、`grep -a` 的 UTF-16 模式）搜索 `flag{`。
3. 命中处即为 flag。典型命令：

```bash
strings -el dump.raw | grep -i 'flag{'
# 或
python -c "import re,sys;d=open('dump.raw','rb').read();print(re.findall(rb'f\x00l\x00a\x00g\x00\{.*?\}',d)[:3])"
```

## 备注
- **公开题解未检索到完整预期解**（Windbg 下从 mailslot 还原加密流程、定位 `personalVaultKernel.sys` 的密钥派生并解密 secret 的完整步骤），本文只记录 W&M 已公开的调试线索与非预期解。
- Ginkgo 战队的 WP 对本题的记录同样只有一句「010 查找得到 flag」。
