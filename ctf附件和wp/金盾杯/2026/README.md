# jdxab — 第八届"金盾信安杯" 网络与数据安全大赛

平台：https://jdxab.ltsec.com/ ｜ 赛事 hash：`09f98254-3e52-4416-b72f-4a1831588526`
赛时：2026-12-13 09:00–17:00

---

## 目录结构

```
D:\桌面\jdxab\
├── web\          15_同名不同人  20_Base64  22_WFS  25_页影✓  26_雨停之后
├── pwn\          17_DEAD_LETTER✓  19_PAC✓  21_android
├── reverse\      2_EREBOS  3_绡锁✓  4_锈蚀的守门人  5_八号机器✓
├── misc\         11_众口铄金  12_暮钟十二响  13_信任链崩塌✓  34_Glass-Relay
├── 密码学\        6_出口管制✓  7_第一个公钥✓  8_无名王的遗嘱  10_错位
├── 理论题\        （本次无）
└── _ops\         脚本、文档、工具
```

每道题统一结构：

```
<题号>_<题目名>\
├── desc.md          平台题目描述（自动拉取）
├── attachments\     原始附件（只读）
├── work\            解题过程产物、脚本
├── exp\             最终 exp
└── flag.txt         解出的 flag（空 = 未解）
```

---

## 战况

**已解 8 题**

| 题号 | 类型 | 题目 | 分值 | Flag |
|---|---|---|---|---|
| 17 | pwn | DEAD LETTER | 350 | `flag{5334d6b3-de75-4132-9273-33384866e881}` |
| 3 | reverse | 绡锁 | 350 | `flag{b7e2c94d18a605f3d7c4e891}` |
| 13 | misc | 信任链崩塌 | 350 | `flag{h1dd3n_numb3r_pr0bl3m_b34ts_th3_cl0ck}` |
| 19 | pwn | PAC | 200 | `flag{23924c1b-c5f8-4c8f-aa11-83ab407146b5}` |
| 6 | 密码学 | 出口管制 | 200 | `flag{6efb186b1aa55f1dc0a5e13c}` |
| 25 | web | 页影 | 200 | （见 web/25_页影/flag.txt） |
| 5 | reverse | 八号机器 | 100 | `flag{112fb8b051eaf38927e35e69}` |
| 7 | 密码学 | 第一个公钥 | 100 | （见 密码学/7_第一个公钥/flag.txt） |

**共 1850 分**

### 未解 12 题

| 题号 | 类型 | 题目 | 分值 | 状态 |
|---|---|---|---|---|
| 15 | web | 同名不同人 | 350 | 待解 |
| 20 | web | Base64 | 400 | 待解 |
| 22 | web | WFS | 350 | 待解 |
| 26 | web | 雨停之后 | 200 | 待解（需靶机） |
| 21 | pwn | android | 500 | 待解 |
| 2 | reverse | EREBOS | 400 | 待解 |
| 4 | reverse | 锈蚀的守门人 | 200 | 待解 |
| 11 | misc | 众口铄金 | 100 | 卡在枚举 |
| 12 | misc | 暮钟十二响 | 200 | B 区点阵已解 |
| 34 | misc | Glass-Relay | 500 | 卡在 HPKE 私钥 |
| 8 | 密码学 | 无名王的遗嘱 | 500 | 待解 |
| 10 | 密码学 | 错位 | 200 | 三层已破，卡最后一步 |

---

## _ops 工具

| 文件 | 用途 |
|---|---|
| `jdxab.py` | 平台客户端：login / list / fetch / submit / open |
| `pull_all.py` | 拉全部题目描述 + 建目录 |
| `auto.py` | 提交（带冷却/防爆破）+ 开容器（web 互斥、pwn 需本地通） |
| `selftest.py` | 53 项工具箱自检 |
| `TOOLBOX.md` / `QUICKREF.md` / `PLAYBOOK.md` | 工具索引 / 速查 / 作战手册 |
| `scratch/` | 各题解题过程中的脚本（134 个） |

**工具链**：WSL Ubuntu-24（pwn）、WSL kali（web）、E:\c逆向（IDA/x64dbg/dnSpy/jadx）、D:\hacker\密码学misc、61 个注册工具
