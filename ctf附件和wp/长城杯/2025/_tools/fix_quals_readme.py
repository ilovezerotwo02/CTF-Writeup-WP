# -*- coding: utf-8 -*-
"""修正初赛 README：附件获取路径描述、总量、题目总表附件列。"""
import io, os, json

ROOT = r"D:\桌面\wp\长城杯\2025"
p = os.path.join(ROOT, "初赛", "README.md")
t = io.open(p, encoding="utf-8").read()

# ---- 1. 题目总表附件列：用真实文件名替换「无」 ----
order = json.load(io.open(os.path.join(ROOT, "初赛", "_order.json"), encoding="utf-8"))
attmap = {}
for direction, name, solved, completeness, att in order:
    attmap[name] = att

import re
lines = t.split("\n")
out = []
for ln in lines:
    m = re.match(r"^\| (AI安全|PWN|Web安全|密码学|流量分析|逆向工程) \| ([^|]+?) \| ", ln)
    if m and m.group(2).strip() in attmap:
        name = m.group(2).strip()
        att = attmap[name]
        cell = att if att.startswith("无附件") else "`%s`" % att
        if name.startswith("SnakeBackdoor-") and name != "SnakeBackdoor-1":
            cell = "共用包（见 -1）"
        # 替换倒数第二个单元格（附件列）
        parts = ln.split("|")
        # parts[0]='' parts[1]=方向 parts[2]=题名 parts[3]=解出数 parts[4]=完整度 parts[5]=附件 parts[6]=题面要点 parts[7]=''
        if len(parts) >= 7:
            parts[5] = " %s " % cell
            ln = "|".join(parts)
    out.append(ln)
t = "\n".join(out)

# ---- 2. 第五节：重写「核实记录」与「踩坑记录」 ----
old_verify = t[t.index("**核实记录**"):t.index("17 个 entry 的分发结果")]
new_verify = """**核实记录**：官方 release 元数据 `size` = **81,641,704 B**，`sha256` = `ca3574d806e7c9f4ef6f38643a86de94abea3227172bbf35fba1110a36ebdf68`，`download_count` = 1931，`published` = 2025-12-28T12:21:42Z。

**实际获取路径（记录踩坑，供复现）**：

1. 直连 `https://github.com/CTF-Archives/2025-CCB-CISCN-Quals/releases/download/attachments/attachments.zip` 多次下载，落地文件为 81,658,088 B / 82,070,131 B 等，**比官方 size 多出 16,384 B 及以上垃圾尾**。`zipfile.ZipFile` 报 `BadZipFile: File is not a zip file`；`Expand-Archive` 报「找不到中央目录结尾记录」。
2. 手工解析该文件：EOCD 记录位于 offset `81641682`，`cdsize=2157`、`cdoff=81639525`、`17 entries`，且 `cdoff + cdsize == 81641682` 自洽 —— 说明**真身长度就是 81,641,704 B**，多出来的都是传输层追加的垃圾。
3. 按官方 size 精确截断（`python` 读到 `81641704` 字节写出 `att_fixed.zip`），`ZipFile` 即可正常打开。**截断这一步是有效的**（早期一版 README 写成「截断也无效」是错的，已更正）。
4. 截断后 `testzip()` 仅剩 2 个坏 entry：`PWN-ram_snoop.zip`（`zlib.error: Error -3 while decompressing data: invalid stored block lengths`）与 `逆向工程-babygame.zip`（`BadZipFile: Bad CRC-32`）—— 损坏位于源包自身的数据区，不是截断造成的。其余 **15/17 entry 一次解压成功**。
5. 这 2 个 entry 改用 release CDN 直链（`release-assets.githubusercontent.com`，带 `se=` 签名，Range 请求可用）做 HTTP Range 分段下载单独补齐，落地后 `zipfile.testzip()` 均返回 `None`。
6. 最终 17 个 entry 全部可解压、CRC 全对，`_tools\\verify_att.py` 复核：**22 个文件、17 个 zip、`testzip()` 全 None**。

"""
t = t.replace(old_verify, new_verify)

# ---- 3. 总量数字 ----
old_total = t[t.index("**17/17 全部落盘**"):t.index("**zip 内没有、纯远程环境的 10 题**")]
new_total = """**17/17 全部落盘**，`attachments\\` 下实际占用 **81,776,562 B = 77.99 MB**（含 5 份 173 B 的 `附件位置.txt` 指路文件）。校验脚本：`..\\_tools\\verify_att.py`。

"""
t = t.replace(old_total, new_total)

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("ok len=%d" % len(t))
