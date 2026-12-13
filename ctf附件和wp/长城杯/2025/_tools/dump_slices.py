# -*- coding: utf-8 -*-
import io, re

p = r"D:\桌面\wp\长城杯\2025\_tools\build_quals.py"
t = io.open(p, encoding="utf-8").read()
for m in re.finditer(r"\('(\w[\w.]*\.md)',\s*(\d+),\s*(None|\d+)\)", t):
    print("%-16s %5s %6s" % (m.group(1), m.group(2), m.group(3)))
