#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BFS 求迷宫 S->H 唯一路径，转成 map 坐标，用 Scene_Maze.decrypt 算出 flag"""
import os, re, sys
from collections import deque

HERE = __file__.replace("\\", "/").rsplit("/", 1)[0]
sys.path.insert(0, HERE)

# 复用 cases.py 的模拟结果
import cases as C
grid = C.grid
W, H = 20, 15
START = (16, 2)     # grid (col,row) ; S
HOME = (18, 6)      # grid ; H

def passable(c, r):
    if not (0 <= c < W and 0 <= r < H): return False
    i = c + 20 * r
    _, res, err, suc, _ = grid[i]
    return err == 0      # 非墙（含 PASS / result=1 / HOME）

# BFS 最短路径（grid 坐标）
q = deque([START])
prev = {START: None}
while q:
    cur = q.popleft()
    if cur == HOME: break
    c, r = cur
    for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nb = (c + dc, r + dr)
        if passable(*nb) and nb not in prev:
            prev[nb] = cur
            q.append(nb)
assert HOME in prev, "no path"
gpath = []
n = HOME
while n is not None:
    gpath.append(n); n = prev[n]
gpath.reverse()
print(f"BFS path: {len(gpath)} grid points, {len(gpath)-1} steps")
print("grid path:", gpath)

# grid -> map 坐标: x = 19-col, y = 14-row
path = [(19 - c, 14 - r) for (c, r) in gpath]
print("map path :", path)
print("L (path.size) =", len(path))

# ---- decrypt ----
s = open(HERE + "/scripts/089_Scene_Maze.rb", "r", encoding="utf-8").read()
lit = re.search(r'CIPHER = "([^"]+)"', s).group(1)
CIPHER = eval('b"' + lit + '"')
out = bytearray()
for i, c in enumerate(CIPHER):
    px, py = path[i % len(path)]
    k = (px * 13 + py * 17 + i * 9 + 23) & 0xFF
    out.append(c ^ k)
print("\nFLAG =", out.decode("latin1"))
print("hex  =", out.hex(" "))
print("prefix/suffix:", out[:6], out[-1:], " len =", len(out))

# 验证 A 值与 k
print("\nA values:", [(13*x + 17*y) & 0xFF for x, y in path[:10]], "...")
