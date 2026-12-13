#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Step: create alias, publish Apollo9 article, like to 100+"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from client import Client, save, jdump, BASE
import urllib.parse

c = Client().login()
print("csrf", c.csrf, "aliases", c.aliases)

# 1. create alias
st, d = c.create_alias()
print("alias", st, json.dumps(d, ensure_ascii=False))
