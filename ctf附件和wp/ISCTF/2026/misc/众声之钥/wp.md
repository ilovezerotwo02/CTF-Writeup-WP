# 众声之钥 — WP

**Flag：`ISCTF{Let_the_frequencies_speak}`**
**vault.zip 密码：`incomprehensibility`**

## 题面拆解

> 有些声音藏得很深（→ 零宽字符），有些声音只是出现得太多（→ 字母频率）。
> 十九连一，便是打开匣子的钥匙。

## 1. "藏得很深"的那条是诱饵

19 篇文章里都嵌了同一段零宽字符，共 **128 个**，用到 4 种码点：

| 码点 | 含义 |
|---|---|
| U+200C | 0 |
| U+200D | 1 |
| U+202C | 2 |
| U+FEFF | 3 |

> 注意 U+202C（POP DIRECTIONAL FORMATTING）很容易被漏掉——只按常见的 200B/200C/200D/FEFF 去筛会得到 122 个，凑不成整数组。

4 进制、每 8 个一组 = 16 位 = 一个 UTF-16 码点：

```python
M = {0x200c:0, 0x200d:1, 0x202c:2, 0xfeff:3}
v = [M[ord(c)] for c in open('note_01.txt',encoding='utf8').read() if ord(c) > 127]
out = ''.join(chr(int(''.join('{:02b}'.format(d) for d in v[i:i+8]), 2))
              for i in range(0, len(v), 8))
# 'ISCTF{FAKE_FLAG}'
```

19 篇全一样，且是 **FAKE_FLAG**。

## 2. "出现得太多"的才是钥匙

每篇都是一个字母的头韵文（主角名字也是同一个字母开头），用相对英文常规频率的比值挑出超频字母：

```python
EN = {'a':8.17,'b':1.49,...}        # 标准英文字母频率
ratio = (count[l]/total*100) / EN[l]
```

| 文件 | 字母 | 文件 | 字母 | 文件 | 字母 |
|---|---|---|---|---|---|
| 01 Bob | b | 08 Eve | e | 15 Owen | o |
| 02 Hugh | h | 09 Edith | e | 16 Lily | l |
| 03 Coco | c | 10 Imogen/Iris | i | 17 Martha | m |
| 04 (violin/mist) | i | 11 Tess | t | 18 Poppy | p |
| 05 Nina | n | 12 (mittens) | i | 19 Susan | s |
| 06 Iris | i | 13 Rory | r | | |
| 07 spy | y | 14 Nanny Nan | n | | |

> note_06 开头写的是 Mira，但正文头韵全是 Iris/i，开头那个名字是幌子；
> 判定时还要把 z/q/x 这种"出现 1~4 次但比值很高"的噪声排除掉。

按文件顺序拼：`b h c i n i y e e i t i r n o l m p s`

## 3. "十九连一" = 19 个字母拼成一个词

`bhciniyeeitirnolmps` 直接当密码是错的。把它当**字母重排**看：

```
multiset = {i×4, e×2, n×2, b, c, h, l, m, o, p, r, s, t, y}  (19 个)
         = INCOMPREHENSIBILITY
```

## 4. 开匣

vault.zip 是 **AES（compress_type=99 / AE-2）**，Python 的 `zipfile` 解不了，用 7-Zip：

```bash
7z x -p"incomprehensibility" vault.zip
cat flag.txt
# ISCTF{Let_the_frequencies_speak}
```

## 踩坑记录

- 零宽字符一定要按 `ord(c) > 127` 全量统计，别预设码点集合。
- 密码是小写全拼，`INCOMPREHENSIBILITY` / `Incomprehensibility` 都不对。
- 7z 报 `ERROR: Wrong password` 和报 `Sub items Errors` 都代表密码错，可以直接拿来当爆破 oracle。
