---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: AbstractMaze
方向: Misc
来源: https://github.com/CTF-Archives/2024-qwbs8, https://cn-sec.com/archives/3364589.html
抓取时间: 2026-12-13
完整度: 摘要
---

# AbstractMaze（Misc · 强网杯 2024 初赛）

## 题面

> I like maze. Give me a maze.

新增附件：`strategy.py`

## 分析

Misc 题，服务端给出 5 个关卡，每关要求提交一张 49x49 的 0/1 迷宫图（`attachments` 里的 `strategy.py` 是官方提供的线上接口脚本，`AbstractMaze-strategy.py`）。判题逻辑是让两个“机器人”从固定起点按各自策略走，比较路径与格子颜色是否满足条件。

or4nge（唯一 AK Misc 的队伍）的解法是**用 PyQt5 写一个 49x49 描点工具**，把格子点成黑白，导出成服务端要的文本格式；再针对每关的判题策略构造地图：

- challenge1：空图直接提交即过。

- challenge2：机器人策略优先「下 → 右 → 上 → 左」，且要求 p1/p2 路径等长；在 (2,2) 位置堵一段，使往下探的路径被判成 badpath。

- challenge3：策略优先向下，同理在底部堆墙。

- challenge4：p1 左拐、p2 右拐，用描点工具找到足够长的路线给 p1 留一段。

- challenge5：策略是贴墙走，用黑白条纹墙铺满整屏（返回色块与来向色块完全重合即可）。


下图为作者描述的描点工具（dedecms 转载页把换行压掉了，代码结构仍可辨认：`GridCell` / `GridWindow` / `output_grid()` / `search()` 自动探路）：


生成地图的脚本骨架（把 47x47 外包一圈 1 变成 49x49，再按关卡填墙）：

```python
def warp(l):
    r = [[1] * 49]
    for row in l:
        r.append([1] + list(row) + [1])
    r.append([1] * 49)
    return r

def show(l):
    return "\n".join("".join(str(c) for c in row) for row in l)

# challenge2：每隔 3 列竖一道墙，再在第 1/2 行开缺口
empty = warp([[0] * 47 for _ in range(47)])
for i in range(1, 48):
    for j in range(3, 47, 3):
        empty[i][j] = 1
for i in range(3, 47, 3):
    empty[1][i] = 0
for i in range(2, 47, 3):
    empty[2][i] = 1
print(show(empty))
```

## flag

该题题解未给出 flag 明文（Misc 判题为服务端返回，作者未贴出）。
