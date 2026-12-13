#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apollo import *

h = login()
for path, name in [("/publish", "publish.html"), ("/assistant", "assistant.html"),
                   ("/article/1", "article1.html")]:
    try:
        st, hh, u = req(path)
        save(name, hh)
        print(path, st, u, len(hh))
    except Exception as e:
        print(path, "ERR", e)
