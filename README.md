# CTF Writeup 与附件归档

个人 CTF 题解与原题附件归档。按赛事、年份、题类、题目分层整理，收录原题附件、解题脚本（exp / solve）以及 Writeup。Writeup 以 Markdown 为主，部分为 Word（docx）与 PDF，已在索引中逐项标注。

## 目录结构

```
ctf附件和wp/
└── <赛事>/
    └── <年份>/                 # 年份不详则不设此层
        └── <题类>/             # web / pwn / re / misc / crypto / mobile 等
            └── <题目>/
                ├── 原题附件（压缩包或原始文件）
                ├── 解压文件
                ├── exp / solve 脚本
                └── <题目>_WP.md
```

每个赛事目录另附 README，列出具体题目与对应题解。

## 赛事索引

| 赛事 | 年份 | Writeup 格式 |
|---|---|---|
| 强网杯 | 2024–2026 | md |
| 长城杯 | 2024–2026 | md |
| ISCC | 2026 | md / docx / pdf |
| ISCTF | 2025–2026 | md / docx / pdf |
| HTUCTF | 2025–2026 | md / pdf |
| 羊城杯 | 2026 | md / docx / pdf |
| 金盾杯 | 2025–2026 | md / pdf |
| 御网杯 | 2026 | md / docx / pdf |
| DASCTF | 2025 | md |
| 软件安全对抗 | 2024–2025 | md / pdf |
| 阿里CTF | 2026 | md |
| furryctf | 2026 | md |
| 启航杯 | 2026 | md / pdf |
| UCSC CTF | 2025 | md |
| TGCTF | 2025 | pdf |
| Junior.Crypt.CTF | 2025 | md |
| Lictf | 2025 | md |
| NepCTF | 2025 | md |
| moectf | 2025 | — |
| BUUCTF | — | md |
| 国外英文版 | — | md / pdf |
| 星盟安全 | — | md（教程跟练） |
| 杂题 | — | md |

## 统计

- 文件总数 14,076；Writeup：Markdown 1,260 篇、Word 77 篇、PDF 26 篇。
- 其余为附件与脚本：压缩包、二进制、源码、镜像等。

## 说明

- 超过 GitHub 单文件 100 MB 上限的附件通过 Git LFS 存储。
- 部分题目同时保留原始压缩包与同名解压目录，内容存在重复。
- 题解中的 flag 为比赛当时的提交值，多数赛题环境已关闭。
