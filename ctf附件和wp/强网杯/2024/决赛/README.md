# 强网杯 2024（第八届）· 决赛（线下赛）

> 官方原称：第八届「强网杯」全国网络安全挑战赛 **线下赛**（本目录按规范统一记为「决赛」）。
> 举办时间：2024-12-06 收官，赛制为 **Jeopardy（常规解题）+ RealWorld（RW，现场挖洞）双赛制**。
> 抓取时间：2026-12-13。初赛（线上赛）见 `..\初赛\README.md`。

## 一句话现状

**决赛没有官方归档。** CTF-Archives 只归档了初赛（`2024-qwbs8`），
`2024-qwbs8-finals` / `2024-qwb-finals` / `2024-qwbs8-final` 三个猜名均 404。
本目录内容来自**公开可抓到的决赛题解**：DexterJie 的线下赛复现长文（Crypto + RealWorld）、
xia0ji233 的决赛 Reverse / Pwn 两篇专文，以及一篇 IRE 专项复现。
因此 Crypto 与 Reverse / Pwn 有实质题解，RealWorld 赛道除 IRE 外以环境信息为主。

## 目录结构

```
决赛\
├─ README.md
└─ 题目\<题名>\
    └─ <题名>_WP.md     ← YAML 头 + 题面 → 分析 → 利用/步骤 → exp → flag
```

决赛无官方附件归档，各题目录**不含 `attachments\`**。

## 题目总表

分值/解出数：官方未公开线下赛逐题分值与解出数，该列统一记「未公开」。

| 题名 | 方向 | 分值/解出数 | WP 完整度 | 附件 | 来源链接 |
|---|---|---|---|---|---|
| Shopping | Crypto | 未公开 | 完整 | 无 | [DexterJie](https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B) |
| bl0ck | Crypto | 未公开 | 完整 | 无 | 同上 |
| fak1 | Crypto | 未公开 | 完整 | 无 | 同上 |
| f2ke | Crypto | 未公开 | 摘要 | 无 | 同上 |
| Signin | Crypto | 未公开 | 摘要 | 无 | 同上 |
| b1ock | Crypto | 未公开 | 摘要 | 无 | 同上 |
| st | Crypto | 未公开 | 仅题目描述 | 无 | 同上 |
| S1mpleVM | Reverse | 未公开 | 完整 | 无 | [xia0ji233 决赛 Reverse](https://xia0ji233.github.io/2024/12/11/qwb2024_final_reverse) |
| UnsafeFile | Reverse | 未公开 | 完整 | 无 | 同上 |
| heap | Pwn | 未公开 | 完整 | 无 | [xia0ji233 决赛 Pwn](https://xia0ji233.github.io/2024/12/08/qwb2024_final) |
| ez_heap | Pwn | 未公开 | 完整 | 无 | 同上 |
| ire | RealWorld | 未公开 | 摘要 | 无 | [IRE 专项复现](https://xz.aliyun.com/t/16684) / [DexterJie](https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B) |
| FXPDF | RealWorld | 未公开 | 仅题目描述 | 无 | [DexterJie](https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B) |
| DataEase | RealWorld | 未公开 | 仅题目描述 | 无 | 同上 |
| gnac | RealWorld | 未公开 | 仅题目描述 | 无 | 同上 |
| ltp | RealWorld | 未公开 | 仅题目描述 | 无 | 同上 |
| OML | RealWorld | 未公开 | 仅题目描述 | 无 | 同上 |
| OPDD | RealWorld | 未公开 | 仅题目描述 | 无 | 同上 |
| rac | RealWorld | 未公开 | 仅题目描述 | 无 | 同上 |
| ts++ | RealWorld | 未公开 | 仅题目描述 | 无 | 同上 |
| Ubp | RealWorld | 未公开 | 仅题目描述 | 无 | 同上 |
| WPNet | RealWorld | 未公开 | 仅题目描述 | 无 | 同上 |
| CuteAnimals | Misc | 未公开 | 仅题目描述 | 无 | 同上 |

### 统计

- 题目总数：**23**（Crypto 7 + Reverse 2 + Pwn 2 + RealWorld 11 + Misc 1）
- WP 完整度：**完整 7 / 摘要 4 / 仅题目描述 12**
  - 完整：Shopping、bl0ck、fak1、S1mpleVM、UnsafeFile、heap、ez_heap
  - 摘要：f2ke、Signin、b1ock、ire
  - 仅题目描述：st、FXPDF、DataEase、gnac、ltp、OML、OPDD、rac、ts++、Ubp、WPNet、CuteAnimals
- 附件：**0 字节**（决赛官方未归档任何附件）

## 赛制说明

### Jeopardy（常规解题赛）

Crypto 7 题，均为「正常算法里藏一个后门/参数缺陷」的路数：
`Shopping`（RSA 素数偏移可被整数除法抹平）、`bl0ck`（AES 轮数被 `& 0b1010 - 1` 降到 7 且参数方向反了）、
`fak1` / `f2ke`（NTRU，利用密文差反推随机多项式）、`Signin`（ECDSA 泄漏 `k.bit_length()`）、
`b1ock`（DES 用 seed 打乱轮序）、`st`（逆向向题目，无公开解法）。

### RealWorld（RW）

每队分配一台真实业务环境虚机，题目是真实开源系统（Foxit PDF Editor Pro、DataEase、Genian NAC、
lighttpd、opnsense、WPS、thinkshop++ 等），目标通常是**拿到权限并篡改指定页面**，
例如 DataEase 是把 `https://ip:81/flag.html` 改成 `hacked by <队伍名>` 的主页。
附件为环境快照 zip，带解压密码（如 DataEase `1IH!TWruaw~o`、FXPDF `klmT0%Gamo+g`），仅开放指定端口，允许回连。

RW 里只有 **ire** 有公开的完整复现（sbgwd VPN 逆向 + 隧道内 80 端口 php 命令注入），故标「摘要」。

## 实质题解要点（供快速检索）

- **Shopping**：`q = p + x`、`x ≈ 2^30`、`n = p(p + x)`、`n - px = p^2` —— 用一次整数除法 `ls[0].N.q` 把 `x` 抹掉即得 `p`，`N % p == 0` 通过检查。
- **bl0ck**：第一轮后 `state = E_k(block1)`，令 `block1 = D_k(b"\x00"*16)` 即让最终 state 归零；坑点是**用 block 当 key 加密 key**。
- **fak1**：`C_i - C_j = pk(r_i - r_j) + (M_i - M_j)` ⇒ `r_i - r_j = ((C_i-C_j)-(M_i-M_j))·pk^{-1} ∈ {-1,0,1}`，9 组差分足够定出 `r_i`，再 `secret = C_0 - M_0 - r_0·pk`。
- **S1mpleVM**：`vmrun(char* input, char* vmcode)` 的 13 个 opcode（取模/push/pop/乘/加/输出/取输入指针/右移取最低位/异或/input++/return/减/除），节点 16 字节；把寄存器值打到 stderr 收集后按 `(x>>y)&1` 的权值（`2 3 67 37 41 11 13 89`…）还原 32 字节 passcode；反调试会**改写 quest 文件**。
- **UnsafeFile**：luac → `unluac_2023_12_24.jar` 还原 lua，注入 `C:\system.dll`，FindCrypt 找到 AES；密钥每字节 `^0x5A` 存在文件倒数第二行、最后一行为 IV；恢复需**先交换高低半字节再异或**：`key[i] = ((key[i]<<4)|(key[i]>>4)) ^ 0x5A`。
- **heap**：libc 2.31-9.16 + `libcrypto.so.1.1`；三限制（堆定死在堆首第一页、超 16 字节被随机 Key 加密、seccomp）对应三对策（unsafe unlink 劫持指针、tcache bin attack 清 Key、orw）。
- **ez_heap**：解码增只分配 `3*len/4`，`add2(base64.b64encode(b'a'*0x19)[:-1])` 使分配 0x20 而实际写入 0x24 字节 → 堆溢出；根因是 `strchr` 遇 `\0` 返回串尾指针、`=` 等同 0。
- **ire**：`start.sh` = `LD_PRELOAD=/home/game/libstrongswan.so.0 /home/game/sbgwd`，`0.0.0.0:45443` 是 VPN、`127.0.0.1:80` 只有隧道内可达；`sub_B9E0` 按 `__ROL2__(*(_WORD *)ptr->opt, 8)` 分派 8 条命令，协议 `b'SlSp' + p32(size) + p8(ver) + p8(auth) + b'b'*10 + p16(opt) + p16(opt7) + p32(ip)`；进隧道后 `ldapTest.php` 存在命令注入，payload `';ls;#`。

## 来源

| # | 来源 | 覆盖 |
|---|---|---|
| 1 | <https://dexterjie.github.io/2024/12/05/赛题复现/2024强网杯线下赛> | Crypto 7 题（task 源码 + 3 题完整 exp）+ RW 12 项环境信息；唯一成体系的线下赛复现长文 |
| 2 | <https://xia0ji233.github.io/2024/12/11/qwb2024_final_reverse> | 决赛 Reverse：S1mpleVM、UnsafeFile |
| 3 | <https://xia0ji233.github.io/2024/12/08/qwb2024_final> | 决赛 Pwn：heap、ez_heap |
| 4 | <https://xz.aliyun.com/t/16684> | 决赛 RealWorld 的 IRE 专项详解 |

## 公众号线索

| 标题 | 出处 | 链接 | 抓取情况 |
|---|---|---|---|
| 2024强网杯线下赛（赛题复现） | DexterJie 博客（个人站，非公众号） | https://dexterjie.github.io/2024/12/05/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF%E7%BA%BF%E4%B8%8B%E8%B5%9B | 已抓正文（43.9k 字） |
| 强网杯S8决赛Reverse writeup | xia0ji233（个人站） | https://xia0ji233.github.io/2024/12/11/qwb2024_final_reverse | 已抓正文（19.1k 字） |
| 强网杯S8决赛pwn writeup | xia0ji233（个人站） | https://xia0ji233.github.io/2024/12/08/qwb2024_final | 已抓正文（16.5k 字） |

> 决赛相关的微信公众号文章**未检索到**：以 `强网杯 2024 决赛 writeup`、`第八届强网杯 线下赛 wp`、
> `强网杯 2024 线下赛 RealWorld` 在 web_search / advanced_search(engine=wechat, sogou) 检索，
> 返回的公众号条目均为赛事报道（如「第八届强网杯收官」「24 个一血」等战报）而非题解，故不登记为线索。

## 未获取清单

| 项 | 缺口 | 说明 |
|---|---|---|
| 全部 23 题 | 官方题面与附件 | 线下赛题面/环境包不对外归档，CTF-Archives 无 finals 仓库；题面只能从公开复现文反推，已在各 WP 的「题面」段注明来源。 |
| FXPDF / DataEase / gnac / ltp / OML / OPDD / rac / ts++ / Ubp / WPNet | **无公开解法** | 公开源只给出环境描述、初始凭据与「展示目标」，未给漏洞点与利用链。WP 标「仅题目描述」并照录原文题目信息。 |
| CuteAnimals | 仅知压缩包密码 | 原帖 RW 密码清单有 `eut&U5RH&Q9j=Misc-CuteAnimals-附件.zip`，但正文无对应条目，题面与环境完全未公开。 |
| st | 仅一句作者记录 | 作者自述未解，只知附件为 `data.bin` + `encrypt`。 |
| f2ke / Signin / b1ock | 原帖标 unsolved | 只贴了 `task.py` / `des.py` / `server.py` 源码，无构造过程；本目录据源码做了原理级分析，标「摘要」，不臆造 exp。 |
| 全 23 题 | 分值 / 解出数 | 官方未公开。仅有一篇战报提到冠军 0x300R（长亭）、亚军 secutopian、季军 DAS、全场 24 个一血。 |
| 全 23 题 | 独立 exp 文件 | 题解脚本以代码块形式内嵌在各自 `<题名>_WP.md`，未拆出单独文件。 |

## 检索记录（已试过的路）

| 检索目标 | 结果 |
|---|---|
| `CTF-Archives/2024-qwbs8-finals`、`2024-qwb-finals`、`2024-qwbs8-final` | 均 404 |
| GitHub 搜索「强网杯 2024 线下赛 writeup」 | 仅 dexterjie 一篇成体系；另有 xia0ji233 两篇专项 |
| `强网杯 2024 决赛 writeup`、`qwb 2024 final` | 命中 DexterJie、xia0ji233、52pojie 转载 |
| `强网杯 2024 线下赛 RealWorld`、`强网杯 RW 题解` | 命中 IRE 专项（xz.aliyun t/16684） |
| 微信公众号（wechat / sogou 引擎） | 只有赛事战报，无题解 |
