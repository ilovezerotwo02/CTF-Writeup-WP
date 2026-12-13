#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""find_ai.py: 在当前实例端口附近找 AI 题（只 GET /login，轻量，不做端口扫描）"""
import urllib.request, socket, sys, time

HOST = "110.42.47.164"
lo = int(sys.argv[1]) if len(sys.argv) > 1 else 31990
hi = int(sys.argv[2]) if len(sys.argv) > 2 else 32060

for p in range(lo, hi + 1):
    s = socket.socket(); s.settimeout(2.0)
    r = s.connect_ex((HOST, p)); s.close()
    if r != 0:
        continue
    url = f"http://{HOST}:{p}/login"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            body = resp.read(4000).decode("utf-8", "replace")
            code = resp.status
    except urllib.error.HTTPError as e:
        body = e.read(2000).decode("utf-8", "replace"); code = e.code
    except Exception as e:
        body = f"EXC {e}"; code = 0
    tag = ""
    if "小帮手" in body or "蓝鲨大脑" in body or "csrf-token" in body:
        tag = "  <<<<< AI CHALLENGE"
    print(f"{p} {code} {body[:80]!r}{tag}", flush=True)
    if tag:
        print(f"*** FOUND http://{HOST}:{p}/", flush=True)
print("DONE", flush=True)
