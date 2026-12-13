# B 线 · 第五届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛，2025-09）

> **本目录不属于「第三届长城杯防护赛（暨第十九届 CISCN）」赛季。**
> 之所以放在 `长城杯\2025\` 下，是因为源素材文件本身位于 `长城杯\2025\`（`第五届长城杯.md`），按「原文件标题保留 + 就地归档」处理；同时为避免与 A 线第三届初赛 32 题混淆，单独成目录 `B线-第五届京津冀蒙\`，不并入 `初赛\`。

---

## 一、为什么单独立目录（归属判定）

原始任务书要求把这份战队复盘「按内容归入 2025 初赛」。核对后判定**不能并入 A 线初赛**，依据如下：

| 判据 | 事实 |
|---|---|
| 赛事名称 | 源文件标题为「**第五届**长城杯」；A 线第三届防护赛全称是「第三届'长城杯'网数智安全大赛（防护赛）」 |
| 题目名零重合 | 本复盘 5 题：文曲签学 / easy_positon / Mini-modelscope / 大型语言模型数据投毒 / RealCheckIn-1。A 线 2025-12-28 初赛 32 题：欺诈猎手的后门陷阱、The Silent Heist、robo、easy_rw、ram_snoop、minihttpd、smart_home、RediShell、JavaSql、0o0o0o0o0、AI_WAF、complexweb、Deprecated、Easy_search、EzJava、hellogate、hjppx、redjs、dedecms、ECDSA、EzFlag、RSA_NestingDoll、SnakeBackdoor-1..6、Eternum、babygame、wasm-login、vvvmmm —— **无一重合** |
| 方向体系不同 | 本复盘用「web / AI / 数据安全」三分类；A 线官方用「AI安全 / PWN / Web安全 / 密码学 / 流量分析 / 逆向工程」六分类，且 A 线的「AI安全」只有 2 题 |
| 时间 | 第五届京津冀蒙初赛为 2025-09；A 线第三届初赛为 2025-12-28 |
| 交叉印证 | `cn-sec.com/archives/4536443.html`（毕方安全实验室）同一篇文章里同时写了「文曲签学 / 大型语言模型数据投毒 / RealCheckIn-1 / EZ_upload / easy_poison」，其行文语境与「第五届长城杯」一致，且该文后半段才转入 A 线决赛题 |

结论：**这是 B 线第五届（京津冀蒙）初赛的战队复盘，不是 A 线第三届防护赛初赛。** 原文件标题「第五届长城杯」保留不改。

---

## 二、题目总表（5 题）

| 题名 | 方向 | 解出数 | WP 完整度 | 附件 | 来源 |
|---|---|---|---|---|---|
| 文曲签学 | Web（终端模拟器 · 目录穿越） | 未公布 | **完整**（含命令与 flag） | `image.png` ✔ 261,429 B | 本地 WanTzz 复盘 |
| easy_positon | AI 安全（PyTorch 模型投毒） | 未公布 | **完整**（含完整 exploit.py 与 flag 截图） | `image 6.png` ✔ 160,544 B | 本地 WanTzz 复盘 |
| Mini-modelscope | AI 安全（TensorFlow SavedModel 恶意计算图） | 未公布 | **完整**（含三个完整脚本与 flag） | 无（纯代码，正文自足） | 本地 WanTzz 复盘 |
| 大型语言模型数据投毒 | AI 安全（PyArmor 静态脱壳） | 未公布 | **完整**（含工具版本、命令、产出文件与 flag） | `image 2.png` ✔ 213,008 B | 本地 WanTzz 复盘 |
| RealCheckIn-1 | 数据安全（流量分析 · Base64） | 未公布 | **完整**（含密文、解码过程与 flag） | `image 5.png` ✔ 539,055 B、`image 1.png` ✔ 48,058 B | 本地 WanTzz 复盘 |

统计：**5 题，WP 完整 5 / 摘要 0 / 仅题目描述 0**；附件 4 个文件共 **1,222,094 B ≈ 1.17 MB**；加上不属单题的 2 张总览截图，目录总计 **2,468,303 B ≈ 2.35 MB**。

> 说明：每题另有 `<题名>_题目.md`，其 `完整度` 标为 `仅题目描述` —— 因为第五届官方未公开发布题面文件，这些文件里放的是**复盘原文中记录的题目提示与环境描述**（原文照录），不是官方题面。

---

## 三、题目要点（供快速检索，全部来自原文）

### 文曲签学（Web）
- 提示：「找到并激活系统隐藏模式」「探索可用的系统指令」。
- 解法：F12 看前端，发现**长按 Fn 键进入调试模式** → `#help` 列出可用指令 → `list` 列文件发现 `HINT`，读取后指向公众号，按公众号提示继续 → `#read ....//....//....//....//flag`（4 组 `....//` 双写绕过）→ `flag{6d26f6a2-d329-4f9b-bd45-55f3887f1acd}`。

### easy_positon（AI · PyTorch）
- 平台下发在线容器，允许上传 `.pth`，后端用 `torch.load` 加载；flag 在容器内，上传恶意模型后网页直接回显。
- 打法：数据投毒——把训练集标签全部翻转（`df['target'] = 1 - df['target']`）后用投毒集重训，得到「失常」模型 `sentiment_model.pth`，上传即触发 flag 回显。原文附完整 `exploit.py`（依赖 `src.model.TextClassifier`、`src.parameters.Parameters`、`src.preprocessing.Preprocessing`、`nltk_data`）。

### Mini-modelscope（AI · TensorFlow）
- 后端加载上传的 TF SavedModel 并执行 `serve` 签名，未限制图内操作 → 把推理换成文件系统操作，并用 `unicode_decode` 编码绕过返回类型检查。
- 三步：① `tf.io.matching_files('/*')` 列根目录；② `tf.io.read_file('/flag')` 读内容；③ `decode.py` 把 float 数字列表 `chr(int(c))` 还原 → `flag{e4c279a2-1f07-4ccd-b33a-db8e839ed5e1}`。
- 三个脚本（`generate_lister_model.py` / `generate_flag_reader_model.py` / `decode.py`）原文完整保留在 WP 里。

### 大型语言模型数据投毒（AI · PyArmor）
- 工具：`https://github.com/Lil-House/Pyarmor-Static-Unpack-1shot` 0.2.0。
- 命令：`python shot.py 大语言模型数据投毒_36fe1f3168a40b009a4d62a5732d7577`。
- 产出：`eval_code33.py.1shot.cdc.py` / `.das` / `.seq`，flag 在 `.das` 中 → `flag{po2iso3ning_su4cces5sfully_triggered}`。

### RealCheckIn-1（数据安全 · 流量分析）
- 追踪流发现可疑字符串 `fffllagg1.txt`，内容为字母间插点号的 Base64：`Z.m.x.h.Z.3.t.k.O.T.g.4.Z.W.I.1.Z.m.N.k.Y.T.E.0.O.D.h.m.Y.T.N.k.M.z.A.y.N.G.E.4.N.z.g.w.Y.m.J.j.Z.H.0.=`
- 去点号 → `ZmxhZ3tkOTg4ZWI1ZmNkYTE0ODhmYTNkMzAyNGE4NzgwYmJjZH0=` → `flag{d988eb5fcda1488fa3d3024a8780bbcd}`。

---

## 四、附件清单

| 文件 | 大小 | 对应题 |
|---|---|---|
| `题目\文曲签学\attachments\image.png` | 261,429 B | 文曲签学（调试模式与 `#read` 回显截图） |
| `题目\easy_positon\attachments\image 6.png` | 160,544 B | easy_positon（上传投毒模型后 flag 回显截图） |
| `题目\大型语言模型数据投毒\attachments\image 2.png` | 213,008 B | 大型语言模型数据投毒（PyArmor 脱壳产出截图） |
| `题目\RealCheckIn-1\attachments\image 5.png` | 539,055 B | RealCheckIn-1（追踪流截图） |
| `题目\RealCheckIn-1\attachments\image 1.png` | 48,058 B | RealCheckIn-1（解码结果截图） |
| `附件汇总\image 3.png` | 550,019 B | 不属单题：战队排名/得分总览 |
| `附件汇总\image 4.png` | 696,190 B | 不属单题：战队排名/得分总览 |

源图片目录另有 `image 3.png`（550,019 B）、`image 4.png`（696,190 B），是原文「二、解题情况」里的**战队排名/得分总览截图**，不属于任何单题，已放入 `附件汇总\`。

**这些 png 是复盘作者的截图，不是官方题目附件。** 第五届官方未公开任何题目附件包。

---

## 五、未获取清单

| 项 | 原因 |
|---|---|
| 官方题面文件 | 第五届京津冀蒙官方未公开发布题面；只能用复盘里记录的提示 |
| 官方题目附件 | 同上，全部题目均为在线环境（Web / AI 容器 / 流量包），无公开下载 |
| `easy_positon` 的 `src/` 依赖与 `train_set.csv` | 属平台下发的容器内文件，复盘未附带 |
| 其余题目的解出数 | 第五届官方未公布逐题解出数 |
| 本场其他题目 | 复盘只写了 WanTzz 做过的 5 题；第五届初赛实际题量未知 |

---

## 六、公众号 / 文章线索

| 线索 | 说明 |
|---|---|
| 文曲签学题内 `HINT` 指向的公众号 | 复盘只写「让找到公众号，根据公众号的提示完成」，**未记录公众号名**；需按题面 HINT 自行查找 |
| `https://cn-sec.com/archives/4536443.html`（毕方安全实验室，原文首发于微信公众号「BeFun安全实验室」） | 含文曲签学（双写绕过）、大型语言模型数据投毒（`cnext-exploit.py`、`?exp=3.14159265358;`、`filetoread=php://filter/convert.base64-encode/resource=/tmp/123`）、RealCheckIn-1、EZ_upload（软链接 tar 打包提权）、easy_poison（`model.fc.weight.mul_(-1.0); model.fc.bias.mul_(-1.0)` 翻转最后一层）—— **可作为本场题目的第二份佐证** |
| 源复盘本身 | `D:\桌面\笔记\src\isctf\CTF-Writeup-WP-main\CTF-Writeup-WP-main\ctf附件和wp\长城杯\2025\第五届长城杯.md`（只读，未改动） |

---

## 七、与 A 线的关系

A 线第三届防护赛（暨第十九届 CISCN）的初赛 / 半决赛 / 总决赛资料在本目录的**上一级**：

- `..\初赛\` —— 2025-12-28 线上，32 题
- `..\半决赛\` —— 2026-03-22 六赛区线下，AWDP 8 题
- `..\决赛\` —— 2026-04-28 福州，15 项

届次辨析详见 `..\README.md` 第二节。
