#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, json, time
sys.path.insert(0, ".")
from chatlib import mk, chat

# 1) 同输入多次，判断是否随机
c = mk()
print("## 同输入重复 6 次")
for i in range(6):
    st, r = chat(c, "你好")
    print(i, json.dumps(r, ensure_ascii=False)[:120])
    time.sleep(2.0)
