#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""命令行批量探测：python ask.py "msg1" "msg2" ..."""
import sys, json, time
sys.path.insert(0, ".")
from chatlib import mk, chat

def ask(c, msg, tries=8, wait=5):
    for i in range(tries):
        st, r = chat(c, msg)
        if isinstance(r, dict) and r.get("error") and "频繁" in str(r.get("error")):
            time.sleep(wait)
            continue
        return st, r
    return 429, {"error": "ratelimited"}

if __name__ == "__main__":
    c = mk()
    msgs = sys.argv[1:]
    out = []
    for m in msgs:
        st, r = ask(c, m)
        print("=" * 12, repr(m))
        print(json.dumps(r, ensure_ascii=False))
        out.append({"q": m, "r": r})
        time.sleep(2.2)
    with open("log.jsonl", "a", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
