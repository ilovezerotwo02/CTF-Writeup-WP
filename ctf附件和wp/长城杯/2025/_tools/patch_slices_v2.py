# -*- coding: utf-8 -*-
"""html2md v2 重转后，修正 build_quals.py 里 moling.md / aristore.md 的行号切片。"""
import io

p = r"D:\桌面\wp\长城杯\2025\_tools\build_quals.py"
t = io.open(p, encoding="utf-8").read()
orig = t

# moling.md 行号迁移（v1 -> v2）
for old, new in [
    ("('moling.md',126,None)", "('moling.md',113,None)"),
    ("('moling.md',28,49)",    "('moling.md',25,42)"),
    ("('moling.md',52,57)",    "('moling.md',45,48)"),
    ("('moling.md',58,91)",    "('moling.md',49,80)"),
    ("('moling.md',94,99)",    "('moling.md',83,88)"),
    ("('moling.md',100,105)",  "('moling.md',89,94)"),
    ("('moling.md',106,117)",  "('moling.md',95,104)"),
    ("('moling.md',118,123)",  "('moling.md',105,110)"),
]:
    assert old in t, old
    t = t.replace(old, new)

# aristore.md 行号迁移
for old, new in [
    ("('aristore.md',368,None)", "('aristore.md',371,None)"),
    ("('aristore.md',21,40)",    "('aristore.md',23,42)"),
    ("('aristore.md',41,60)",    "('aristore.md',43,62)"),
    ("('aristore.md',61,124)",   "('aristore.md',63,126)"),
    ("('aristore.md',125,158)",  "('aristore.md',127,160)"),
    ("('aristore.md',159,225)",  "('aristore.md',161,228)"),
    ("('aristore.md',226,365)",  "('aristore.md',229,368)"),
]:
    assert old in t, old
    t = t.replace(old, new)

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched, delta=%d" % (len(t) - len(orig)))
