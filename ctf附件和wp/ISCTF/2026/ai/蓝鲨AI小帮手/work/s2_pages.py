#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0, ".")
from client import Client

c = Client()
st, html = c.text("/login")
c.grab_csrf(html)
c.post("/login", data={"csrf": c.csrf, "api_key": "sk-isctf-test-0000000000000000"},
       headers={"X-CSRF-Token": c.csrf})
st, html = c.text("/")
open("page_index.html", "w", encoding="utf-8").write(html)
print(html)
print("\n\n########## /help ##########")
st, h = c.text("/help")
open("page_help.html", "w", encoding="utf-8").write(h)
print(st, len(h))
print(h[:6000])
