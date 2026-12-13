#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""probe_ports.py: 在 110.42.47.164 上找仍然存活的本题目实例（HTTP 层判定）"""
import urllib.request, concurrent.futures as cf

HOST = "110.42.47.164"
PORTS = list(range(31980, 32060))


def chk(p):
    url = f"http://{HOST}:{p}/healthz"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "probe"})
        with urllib.request.urlopen(req, timeout=1.5) as r:
            body = r.read(200).decode("utf-8", "replace")
            return (p, r.status, body)
    except Exception as e:
        return None


alive = []
with cf.ThreadPoolExecutor(max_workers=120) as ex:
    for r in ex.map(chk, PORTS):
        if r:
            print("ALIVE", r, flush=True)
            alive.append(r)
print("DONE", alive)
