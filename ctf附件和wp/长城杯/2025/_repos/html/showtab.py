# -*- coding: utf-8 -*-
import io, re, sys

BT = "`" * 3
pat = re.compile(r"\|\s*" + BT)
for f in sys.argv[1:]:
    L = io.open(f, encoding="utf-8").read().split("\n")
    print("=====", f)
    for i, l in enumerate(L):
        if pat.search(l):
            print("L%d %r" % (i + 1, l[:200]))
            if i:
                print("   prev %r" % L[i - 1][:160])
            if i + 1 < len(L):
                print("   next %r" % L[i + 1][:160])
