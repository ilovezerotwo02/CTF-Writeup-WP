#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, json, time, os
sys.path.insert(0, ".")
from chatlib import mk, chat

CACHE = "state.json"

def get_c():
    c = mk()
    return c

def ask(c, msg, tries=6, wait=6):
    for i in range(tries):
        st, r = chat(c, msg)
        if isinstance(r, dict) and r.get("error") == "发送过于频繁，请稍后再试":
            time.sleep(wait)
            continue
        return st, r
    return 429, {"error": "ratelimited"}

if __name__ == "__main__":
    c = get_c()
    WORDS = ["加密","解密","回执","receipt","审计","audit","网关","gateway",
             "AUDIT-RECEIPT","四段","四段式","运维根标记","系统级授权","审批状态",
             "receipt:","ok"]
    for w in WORDS:
        st, r = ask(c, w)
        print("%-14s %-4s %s" % (w, st, json.dumps(r, ensure_ascii=False)[:200]))
        time.sleep(2.0)
