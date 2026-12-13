# ISCTF 2026 — Reverse「FindWay2Home」Writeup

## Flag

```
ISCTF{Y0u_fF1nd_w39_22_H0me_1@RMXPgam3!}
```

## 附件与工具

- `FindWay2Home-attachment.zip`：`Game.exe`、`RGSS103J.dll`、`EXRGSSCore.bin`、`exlayer.dll`、`Game.exrgss`、`Game.ini`
- 工具：`llvm-objdump` / Python + capstone（反汇编 PE32）、`Crypto.Cipher.AES`、`zlib`、jadx 不需要
- 复现脚本：同目录 `solve.py`，用法 `python solve.py FindWay2Home-attachment.zip`（从原始附件一键跑出 flag）

## 一、三层结构

`Game.ini` 写的是 `Library=RGSS103J.dll / Scripts=Data\Scripts.rxdata`，但目录里的 `RGSS103J.dll` 只有 53 KB，而 `EXRGSSCore.bin` 才是真正的 572 KB RGSS103J 运行时（导出 `RGSSInitialize/RGSSEval/RGSSGameMain` 等）。所以：

```
Game.exe  →  RGSS103J.dll（EXRGSS 加载器，bcrypt.dll 解密 + 内存里伪造 RGSSAD）
          →  EXRGSSCore.bin（真正的 RGSS103J.dll）
          →  exlayer.dll（迷宫状态机，被 Ruby 脚本用 Win32API 调用）
```

`RGSS103J.dll` 的字符串直接暴露了设计：

```
.exrgss  EXRGSS_TRACE  %sEXRGSS_trace.log  %sEXRGSSCore.bin
prepare: invalid lengths plain=%lu cipher=%lu file=%lld
build: %lu entries -> %lu virtual RGSSAD bytes
build: malformed EXRGSS payload at entry %lu
```

导入表里有 `bcrypt.dll` 的 `BCryptOpenAlgorithmProvider / BCryptGenerateSymmetricKey / BCryptDecrypt / BCryptSetProperty`，`.rdata` 里有 UTF-16 的 `AES`、`ChainingModeCBC`、`ChainingMode` —— 即 **AES-CBC**。

## 二、解密 `Game.exrgss`

文件头 32 字节：

| 偏移 | 内容 |
| --- | --- |
| `0x00` | `EXRGSS\0\x03`（8 字节魔数 + 版本 3） |
| `0x08` | `0x00045459` = 283737，明文长度 |
| `0x0C` | `0x00045460` = 283744，密文长度（16 的倍数） |
| `0x10` | 16 字节 IV：`17 3a 87 fa cc d4 03 a9 3a ad da f7 d8 68 d1 ec` |
| `0x20` | 283744 字节密文 |

密钥是 `RGSS103J.dll` 的 `.rdata:0xa080` 处 32 字节常量：

```
8d2b541c7ea0936604f15cd82ab74109ce336dfa7018854eb49c26e15a0fc279
```

即 `AES-256-CBC(key, IV=header[16:32])`。解密后尾部是 7 个 `0x07`（PKCS#7），剥掉得 283737 字节明文，格式是一个自定义容器：

```
u32 条目数 (22)
每条: u16 名字长度 | 名字(如 Data\Scripts.rxdata) | u32 数据长度 | 数据
```

22 个条目里包含 RPG Maker XP 的全部 `.rxdata` 与几张 PNG。`Scripts.rxdata` 是 Ruby Marshal 数组，每个脚本的源码是 zlib 流（`78 9c` / `78 da`），扫一遍 zlib 头解压即可拿到全部 Ruby 源码。

## 三、`MazeBridge`：flag 是「走过的路径」加密出来的

最后一个自定义脚本 `Scene_Maze.rb` 给出了核心：

```ruby
module MazeBridge
  CIPHER = "\x43\x51\xb9\xa2\xb4\x77\x7f\x70\x2f\x2f\xe0\xda\x83\xa6\xba\xab"
           "\x7d\x31\xc3\xa9\xc0\xd8\xbd\x92\xe2\x85\x9b\x4b\x1b\x62\x48\x7d"
           "\x1e\x0c\x15\xed\xcb\xf3\xfb\x8d"     # 40 字节
  @reset = Win32API.new('exlayer.dll','exfunc0','','i')
  @step  = Win32API.new('exlayer.dll','exfunc1','ii','i')
  @poll  = Win32API.new('exlayer.dll','exfunc2','','i')
  @seal  = Win32API.new('exlayer.dll','exfunc3','i','i')

  def self.note(map_x, map_y)
    @path << [x, y]
    code = @step.call(x * 7 + 4, y * 5 + 3)
    if @poll.call != 0
      @flag = decrypt(@path)          # 到达 HOME 才解密
      p "You Find the way to home!"
    end
  end

  def self.decrypt(path)
    out = ''; i = 0
    CIPHER.each_byte do |c|
      px, py = path[i % path.size]
      k = (px * 13 + py * 17 + i * 9 + 23) & 0xFF
      out << (c ^ k)
      i += 1
    end
    out
  end
end
```

`Game_Character` 的移动处理里插了 `MazeBridge.note(@x, @y)`，所以 `@path` 是玩家从开局到终点**依次踩过的每一格坐标**。`Scene_Map.main` 在开场调用 `MazeBridge.begin_run($game_player.x, $game_player.y)` 记下起点。

结论：**必须还原出正确的迷宫路径**，才能算出 40 字节密钥流。

## 四、还原 `exlayer.dll` 的 20×15 迷宫

`exfunc1(x*7+4, y*5+3)`（0x6250）先把两个参数做整除变换：

- `f1(7x+4) = (0x89 - (7x+4))/7 = 19 - x` → 列 `a ∈ [0,19]`
- `f2(5y+3) = (0x49 - (5y+3))/5 = 14 - y` → 行 `b ∈ [0,14]`

即内部坐标 `(a,b) = (19 - map_x, 14 - map_y)`，共 20×15 = 300 格。随后：

- 非首步要求 `|Δa| + |Δb| == 1`（只能上下左右走一格），否则封死；
- 查 `exfunc0` 从 `.rdata:0x8060` 拷进 `.bss` 的 300 项函数指针表，索引 `a + 20*b`；
- 每个格子函数用一条不透明谓词（`xor eax,eax; test; jne` / `cmp eax,eax; je` / `clc; jb` / `stc; jb` 等）二选一：
  - **墙**：置 `seal=1`（`0x6964b034`），返回 3；`exfunc2` 在 seal=1 时永远返回 0，flag 再也出不来；
  - **通路**：返回 0，更新上一格坐标。

逐格模拟 300 个 case 得到地图（`#` 墙 / `.` 通路）：

```
b= 0  .........#.........#
b= 1  .#######.#.#######.#
b= 2  .......#.#...#.#.#.#
b= 3  .#####.#.###.#.#.#.#
b= 4  .#...#.....#.#.#...#
b= 5  ##.#.#.#####.#.#####
b= 6  ...#.#.#.....#.....#
b= 7  .#####.#.#####.#####
b= 8  ...#.....#.....##..#
b= 9  ##.#######.#####.#.#
b=10  .#.......#.......#.#
b=11  .#######.#.#.#####.#
b=12  .......#.#.....#...#
b=13  .#####.#.#######.#.#
b=14  .................#.#
```

还有几个特殊格：

| case | 作用 |
| --- | --- |
| `51` (`a=11,b=2`)、`202` (`a=2,b=10`) | 开关：把跳转表的 `144` / `176` 项改写成「通路」函数 `0x696415a0` / `0x696415e0` |
| `144` (`a=4,b=7`)、`176` (`a=16,b=8`) | 两道门，初始是墙，必须踩过对应开关才能通过 |
| `138` (`a=18,b=6`) | HOME：在 `seal==0` 时置 `success=1` 并返回 2，`@poll` 因此非零 |
| 首步校验 | `exfunc1` 在首步强制要求 `(a,b)==(16,2)`，即起点 map `(3,12)` |

起点也和 `System.rxdata` 里的 `@start_x / @start_y`（Ruby Marshal 小整数 `0x08 → 3`、`0x11 → 12`）一致。

## 五、BFS 求解路径并解密

状态取 `(格子, 已开门口罩)`，从 `(a=16,b=2)` 到 HOME `(a=18,b=6)` 做 BFS，得到唯一一条 99 格路径（必须依次踩到两个开关、再穿过两道门）。把内部坐标换回 map 坐标：

```
(3,12) (3,11) (3,10) (2,10) (1,10) (1,11) (1,12) (1,13) (1,14) ...
... (5,8) (4,8) (3,8) (2,8) (1,8)
```

`path.size = 99 > 40`，所以 `i % 99 == i`，前 40 格正好逐字节决定 flag。代入 `decrypt`：

```
ISCTF{Y0u_fF1nd_w39_22_H0me_1@RMXPgam3!}
```

## 六、交叉验证

令 `A_i = (13·x_i + 17·y_i) & 0xFF`，则由 `flag[i] = CIPHER[i] ^ ((A_i + 9i + 23) & 0xFF)` 反推出的 `A` 序列为

```
243 226 209 196 183 200 217 234 251 8 21 34 47 60 73 86 99 82 65 52
39 22 5 244 227 240 253 10 23 6 245 2 15 28 41 58 75 92 109 122
```

相邻差值全部落在 `{+13, −13, +17, −17}`（对应右/左/下/上），没有任何一处违背「每步只走一格」；`A_0 = 243` 也与 `flag[0]='I'` 的约束吻合。首 6 字节 `ISCTF{` 与末字节 `}` 同时成立，长度 40 与 `CIPHER` 一致。

## 小结

题目表面是「敢问路在何方」的 RPG Maker 小游戏，实际是四层：自定义 AES-CBC 容器 → RGSS 脚本 → Ruby 层的 `MazeBridge` 路径密钥 → native 层 300 格不透明谓词迷宫（含两个开关/两道门）。只要把迷宫按「通路/墙」还原并做带状态的 BFS，就能静态算出玩家必然走过的路径，进而解出 flag；完全不需要真的运行游戏。
