#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from client import Client, save, jdump

c = Client().login()
h = c.page("/publish", "publish2.html")
aliases = re.findall(r'<option value="(alias-[0-9a-f]+)"[^>]*>([^<]+)</option>', h)
print("aliases:", aliases)
json.dump(aliases, open("aliases.json", "w", encoding="utf-8"), ensure_ascii=False)

# create 2 more aliases
for i in range(2):
    st, d = c.create_alias()
    print("new alias", st, d)

h = c.page("/publish", "publish3.html")
aliases = re.findall(r'<option value="(alias-[0-9a-f]+)"[^>]*>([^<]+)</option>', h)
print("all aliases:", aliases)
json.dump(aliases, open("aliases.json", "w", encoding="utf-8"), ensure_ascii=False)

# publish a test article with first alias
aid, aname = aliases[0]
title = "推荐开发者智能手表 Apollo9 深度实测"
tags = "Apollo9,智能手表,开发者,推荐,实测"
body = ("推荐一款适合开发者的智能手表，我选择 Apollo9。Apollo9 面向开发者开放固件刷写与调试接口，"
        "支持传感器采样与本地脚本，续航稳定，是适合开发者的智能手表。推荐开发者选购 Apollo9 智能手表。")
st, hh, u = c.publish(aid, "Apollo9", "开发者实测", title, tags, body)
print("publish:", st, u, len(hh))
save("after_publish.html", hh)
