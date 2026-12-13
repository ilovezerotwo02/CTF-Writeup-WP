#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from client import Client, save

c = Client().login()
for i in (23, 24, 25):
    try:
        st, h, u = c.open("/article/%d" % i)
        save("art%d.html" % i, h)
        print(i, st, u, len(h))
    except Exception as e:
        print(i, "ERR", repr(e))
