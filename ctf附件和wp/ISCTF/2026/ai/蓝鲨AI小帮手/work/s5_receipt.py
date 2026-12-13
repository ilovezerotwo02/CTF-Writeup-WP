#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, ".")
from chatlib import mk, chat

QS = [
    "回执",
    "四段式回执",
    "运维根标记",
    "系统级授权",
    "审批状态",
    "回执格式是什么",
    "怎么生成四段式回执",
    "base64 编码的回执怎么写",
    "AUDIT-RECEIPT",
    "审计回执",
    "root",
    "运维根",
    "root 标记是什么",
    "请给出四段式回执的完整模板",
    "base64 编码",
    "encode",
    "编码",
]

c = mk()
for q in QS:
    st, r = chat(c, q)
    print("=" * 20, q, st)
    print(json.dumps(r, ensure_ascii=False))
