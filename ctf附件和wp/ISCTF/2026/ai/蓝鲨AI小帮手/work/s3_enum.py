#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, ".")
from chatlib import mk, chat

PATHS = ["/api/chat", "/api/history", "/api/messages", "/api/session", "/api/me",
         "/api/status", "/api/health", "/api/debug", "/api/env", "/api/flag",
         "/api/system", "/api/prompt", "/api/config", "/api/logs", "/api/admin",
         "/admin", "/debug", "/console", "/server-status", "/metrics", "/health",
         "/api/v1/chat", "/api/receipt", "/receipt", "/audit", "/api/audit",
         "/source", "/app.py", "/main.py", "/static/../app.py", "/.git/HEAD",
         "/static/js/chat.js", "/static/js/login.js", "/robots.txt", "/sitemap.xml",
         "/api/docs", "/docs", "/openapi.json", "/api/openapi.json"]

c = mk()
for p in PATHS:
    st, h, b = c.get(p)
    body = b.decode("utf-8", "replace")
    print("%-28s %-4s len=%-6s %s" % (p, st, len(body), body[:160].replace("\n", " ")))
