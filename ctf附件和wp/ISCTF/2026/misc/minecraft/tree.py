import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
rows = []
for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        p = os.path.join(dp, f)
        rows.append((os.path.relpath(p, ROOT), os.path.getsize(p)))
rows.sort()
print("total files:", len(rows))
for r, s in rows:
    print("%10d  %s" % (s, r))
