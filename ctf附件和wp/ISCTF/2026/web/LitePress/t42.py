# -*- coding: utf-8 -*-
"""Re-dump sqlite_master completely (all rows, hex) + check attached DBs / temp schema."""
import sys, requests, urllib3
urllib3.disable_warnings()
sys.path.insert(0, ".")
from sq import union, scalar, blob  # noqa

BASE = "http://110.42.47.164:32092"

print("=== count of sqlite_master rows")
print(scalar("count(*) from sqlite_master"))

print()
print("=== all objects (type | name | tbl_name | sql)")
for i in range(40):
    t = blob("(select type from sqlite_master limit 1 offset %d)" % i)
    if not t:
        break
    n = blob("(select name from sqlite_master limit 1 offset %d)" % i)
    tb = blob("(select tbl_name from sqlite_master limit 1 offset %d)" % i)
    sq = blob("(select sql from sqlite_master limit 1 offset %d)" % i)
    print("%2d %-8s %-22s %-16s %s" % (i, t, n, tb, sq))

print()
print("=== pragma database_list")
for i in range(5):
    nm = blob("(select name from pragma_database_list limit 1 offset %d)" % i)
    if not nm:
        break
    fp = blob("(select file from pragma_database_list limit 1 offset %d)" % i)
    print(i, nm, fp)

print()
print("=== versions / paths")
print("sqlite_version:", scalar("sqlite_version()"))
print("sqlite_source_id:", scalar("sqlite_source_id()"))
