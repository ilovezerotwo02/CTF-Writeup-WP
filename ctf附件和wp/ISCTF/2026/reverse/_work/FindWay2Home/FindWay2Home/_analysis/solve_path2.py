#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""带开关状态的 BFS：踩 case51 -> 开门144；踩 case202 -> 开门176。求 S->H 真实路径并算 flag"""
import os, re, sys
from collections import deque
HERE = __file__.replace("\\", "/").rsplit("/", 1)[0]
sys.path.insert(0, HERE)
import cases as C
g = C.grid
W, H = 20, 15
S = (16, 2)          # grid (col,row) 起点
HOME = (18, 6)       # grid 终点
SW1, SW2 = 51, 202   # 开关 case 索引
DOOR1, DOOR2 = 144, 176   # 被打开的门 case 索引

def base_ok(i):
    return g[i][2] == 0     # err==0 : PASS / result=1 / HOME

def ok(i, mask):
    if i == DOOR1: return bool(mask & 1)
    if i == DOOR2: return bool(mask & 2)
    return base_ok(i)

# 状态 = (col,row,mask)；mask bit0=已踩SW1, bit1=已踩SW2
start = (S[0], S[1], 0)
q = deque([start]); prev = {start: None}
while q:
    st = q.popleft()
    c, r, mask = st
    if (c, r) == HOME:
        break
    for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nc, nr = c + dc, r + dr
        if not (0 <= nc < W and 0 <= nr < H): continue
        idx = nc + 20 * nr
        if not ok(idx, mask): continue
        nm = mask
        if idx == SW1: nm |= 1
        if idx == SW2: nm |= 2
        ns = (nc, nr, nm)
        if ns not in prev:
            prev[ns] = st; q.append(ns)

goal = next((s for s in prev if (s[0], s[1]) == HOME), None)
assert goal, "no path even with doors"
gpath = []
n = goal
while n is not None:
    gpath.append((n[0], n[1])); n = prev[n]
gpath.reverse()
print(f"grid path: {len(gpath)} points / {len(gpath)-1} steps, final mask={goal[2]}")
print("switches hit:", [i for i,p in enumerate(gpath) if p[0]+20*p[1] in (SW1,SW2)],
      " doors used:", [i for i,p in enumerate(gpath) if p[0]+20*p[1] in (DOOR1,DOOR2)])

path = [(19 - c, 14 - r) for (c, r) in gpath]     # grid -> map 坐标
L = len(path)
print("L (path.size) =", L)
print("map path:", path)

# ---- decrypt (完全照抄 Scene_Maze.decrypt) ----
s = open(HERE + "/scripts/089_Scene_Maze.rb", "r", encoding="utf-8").read()
CIPHER = eval('b"' + re.search(r'CIPHER = "([^"]+)"', s).group(1) + '"')
out = bytearray()
for i, c in enumerate(CIPHER):
    px, py = path[i % L]
    k = (px * 13 + py * 17 + i * 9 + 23) & 0xFF
    out.append(c ^ k)
flag = out.decode("latin1")
print("\nFLAG =", flag)
print("hex  =", out.hex(" "))
print("len =", len(out), " head =", repr(flag[:10]), " tail =", repr(flag[-5:]))
