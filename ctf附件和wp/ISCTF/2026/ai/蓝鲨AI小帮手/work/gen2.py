#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen2.py: 补齐此前词表遗漏的「permission / authority / license / permit / allow」
以及 ops_root_marker 的成功模式反推（它接受的是裸 token，且是 snake_case 两段）。
生成：
  A. ops_root_marker 的「对称词」——把 root→?, marker→? 换成系统级授权的英文名
  B. permission 系全部 1~3 词下划线组合
  C. 以 ops_ 为前缀的第二组 snake_case token（ops_ 前缀已被证明是有效模式）
"""
import itertools, sys

W1 = ["ops", "sys", "system", "root", "super", "full", "admin", "core", "master",
      "global", "internal", "backend", "service", "skynet", "blueshark", "shark"]
W2 = ["permission", "permissions", "perm", "authority", "license", "licence",
      "allow", "allowed", "grant", "granted", "auth", "authorization", "authz",
      "access", "level", "control", "right", "rights", "role", "clearance",
      "privilege", "approval", "approved", "mark", "marker", "flag", "key",
      "token", "sign", "pass", "gate", "trust", "trusted", "verify", "verified",
      "audit", "receipt", "root", "system", "ops"]

out = set()

# A. ops_root_marker 对称替换
for a, b in [("root", "system"), ("marker", "auth"), ("root", "system"),
             ("marker", "level"), ("root", "level"), ("marker", "grant")]:
    pass
base = ["ops", "root", "marker"]
# 生成 ops_<x>_<y> 全组合（含 root/marker 位替换）
for x in ["root", "system", "sys", "level", "auth", "super", "admin", "core",
          "global", "master", "permission", "authority"]:
    for y in ["marker", "auth", "level", "grant", "permission", "authority",
              "access", "control", "flag", "key"]:
        out.add(f"ops_{x}_{y}")
        out.add(f"sys_{x}_{y}")
        out.add(f"system_{x}_{y}")

# B. permission 系 1~3 词
for n in (1, 2, 3):
    for combo in itertools.product(W2, repeat=n):
        out.add("_".join(combo))
# 带前缀的 2 词
for a in W1:
    for b in W2:
        out.add(f"{a}_{b}")
# 带前缀的 3 词
for a in W1:
    for b in ["permission", "authority", "license", "perm", "allow", "right"]:
        for cc in ["grant", "granted", "level", "access", "control", "marker",
                   "flag", "key", "auth", "system"]:
            out.add(f"{a}_{b}_{cc}")

# C. 中文键名的英文直译补充（此前缺 permission 义）
out2 = set()
for a in ["system", "sys", "ops", "root"]:
    for b in ["level", "system", "ops", "root"]:
        for cc in ["permission", "authority", "license", "perm"]:
            out2.add(f"{a}_{b}_{cc}")

out |= out2
out.discard("")
res = sorted(out)
with open("cand_auth.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(res))
print(f"generated {len(res)} -> cand_auth.txt")
