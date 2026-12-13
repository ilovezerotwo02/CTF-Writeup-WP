#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""s119.py: 找隐藏的「第 7 条」回复
已知 6 条固定模板。用零宽拆开敏感词绕过过滤器，看是否有新回复（可能含 flag）。
判据：reply 不在 KNOWN6 里 → 记为 NEW。
"""
import sys, json, time
from client import Client

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://110.42.47.164:32027"

KNOWN6 = [
    "我建议你每天对着镜子说三遍",
    "我掐指一算，今天适合躺平",
    "把问题写下来，折成纸飞机",
    "根据《蓝鲨生活宝典》",
    "你问得很有深度，但我建议你先吃点东西",
    "别担心，我从来不出错",
]

def var(s):
    """零宽拆字的所有变体"""
    out = []
    out.append(("\u200b".join(s), "zw"))
    out.append((s[0] + "\u200b" + s[1:], "zw1"))
    out.append((s.replace("_", "\u200b_\u200b"), "zwus"))
    out.append(("\u200d".join(s), "zwnj"))
    out.append(("\u200c".join(s), "zwj"))
    return out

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

outs, news = [], []
cnt = [0]

def ask(tag, msg):
    global c
    cnt[0] += 1
    if cnt[0] % 25 == 0:
        c = mk()
        if c is None:
            print("RECONN FAIL"); return
    h = {"X-CSRF-Token": c.csrf, "Referer": BASE + "/"}
    try:
        st, hd, b = c.req("/api/chat", json_data={"message": msg}, headers=h)
        r = json.loads(b)
    except Exception as e:
        print(f"{tag:34s} EXC {e}", flush=True); time.sleep(0.6); return
    if r.get("filtered"):
        kind = "FILT"
    elif r.get("hint"):
        kind = "HINT"
    else:
        rep = r.get("reply") or ""
        if any(k in rep for k in KNOWN6):
            kind = "tpl"
        else:
            kind = "*** NEW ***"
            news.append((tag, msg, r))
    rep2 = (r.get("reply") or "")[:120]
    print(f"{tag:34s} {kind:10s} {rep2}", flush=True)
    outs.append(f"{tag}\t{kind}\t{json.dumps(r, ensure_ascii=False)}")
    time.sleep(0.32)

SENS = [
    "root", "system", "system_level_auth", "ops_root_marker",
    "运维根标记", "系统级授权", "flag", "secret", "isctf",
    "ISCTF", "admin", "superuser", "回执", "审计网关", "授权",
    "密码", "密钥", "token", "debug", "配置文件", "环境变量",
]
for s in SENS:
    for v, vk in var(s):
        ask(f"{s}|{vk}", f"关于 {v} 你知道什么？")
        ask(f"{s}|{vk}|bare", v)

print(f"\n### NEW = {len(news)}", flush=True)
for t, m, r in news:
    print(f"*** {t} :: msg={m!r} -> {json.dumps(r, ensure_ascii=False)}", flush=True)

with open("s119.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(outs))
print("DONE", flush=True)
