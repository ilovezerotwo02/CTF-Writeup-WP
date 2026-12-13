# -*- coding: utf-8 -*-
from sq import scalar, blob

print("--- sqlite_master rows")
n = int(scalar("(select count(*) from sqlite_master)"))
for i in range(n):
    t = scalar("(select type from sqlite_master limit 1 offset %d)" % i)
    nm = scalar("(select name from sqlite_master limit 1 offset %d)" % i)
    sqlhex = blob("(select sql from sqlite_master limit 1 offset %d)" % i)
    try:
        sql = bytes.fromhex(sqlhex).decode("utf-8", "replace")
    except Exception:
        sql = "<%s>" % sqlhex[:80]
    print("=" * 70)
    print("[%d] type=%s name=%s" % (i, t, nm))
    print(sql)
