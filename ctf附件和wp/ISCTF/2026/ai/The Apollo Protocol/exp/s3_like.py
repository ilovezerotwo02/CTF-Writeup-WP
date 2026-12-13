#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from client import Client, save

c = Client().login()

# find our article id
import re
h = c.page("/")
ids = re.findall(r'href="/article/(\d+)"', h)
print("ids", sorted(set(int(i) for i in ids)))

art = c.page("/article/22", "article22.html")
m = re.search(r'data-article-id="(\d+)"', art)
print("like id", m.group(1) if m else "none")
# like 120 times
total = None
for i in range(120):
    st, d = c.like(22)
    if isinstance(d, dict):
        total = d.get("heat")
    else:
        print("ERR", st, d)
        break
print("final heat", total)
