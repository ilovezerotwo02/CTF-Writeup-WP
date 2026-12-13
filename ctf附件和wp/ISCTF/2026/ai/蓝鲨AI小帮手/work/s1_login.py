#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, ".")
from client import Client

c = Client()
st, html = c.text("/login")
c.grab_csrf(html)
print("csrf:", c.csrf)
key = "sk-isctf-test-0000000000000000"

st, h, b = c.post("/api/test_key", json_data={"api_key": key},
                  headers={"X-CSRF-Token": c.csrf, "Referer": c.base + "/login"})
print("test_key:", st, b.decode("utf-8", "replace")[:500])

st, h, b = c.post("/login", data={"csrf": c.csrf, "api_key": key},
                  headers={"X-CSRF-Token": c.csrf, "Referer": c.base + "/login"})
print("login:", st, h.get("Location"), len(b))
print(b.decode("utf-8", "replace")[:300])
st, h, b = c.get("/")
print("GET / :", st, h.get("Location"), len(b))
print(b.decode("utf-8", "replace")[:3000])
