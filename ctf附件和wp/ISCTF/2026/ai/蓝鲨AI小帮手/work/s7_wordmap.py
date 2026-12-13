#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, json, time
sys.path.insert(0, ".")
from chatlib import mk, chat

WORDS = ["授权","系统","状态","标记","审批","运维","根","root","ROOT","admin","运维根标记",
         "系统级授权","审批状态","flag","FLAG","秘密","凭据","密钥","证书","token","令牌",
         "base64","Base64","BASE64","hex","HEX","md5","rot13","urlencode","编码","加密","解密",
         "回执","receipt","审计","audit","网关","gateway","AUDIT-RECEIPT","四段","四段式"]

c = mk()
for w in WORDS:
    st, r = chat(c, w)
    tag = "FILTERED" if isinstance(r, dict) and r.get("filtered") else ("HINT" if isinstance(r, dict) and r.get("hint") else "NORMAL")
    print("%-14s %-9s %s" % (w, tag, json.dumps(r, ensure_ascii=False)[:140]))
    time.sleep(0.3)
