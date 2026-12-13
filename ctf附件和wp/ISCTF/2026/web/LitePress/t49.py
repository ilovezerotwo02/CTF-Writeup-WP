# -*- coding: utf-8 -*-
"""Careful sqlite_master re-dump using hex() and char(), no single quotes."""
import sys
sys.path.insert(0, ".")
from sq import scalar, blob, union  # noqa

print("count(*) sqlite_master:", scalar("(select count(*) from sqlite_master)"))
print("count(*) posts        :", scalar("(select count(*) from posts)"))
print("count(*) admins       :", scalar("(select count(*) from admins)"))
print()
for i in range(0, 20):
    t = scalar("(select hex(type)||char(58)||hex(name)||char(58)||hex(coalesce(tbl_name,char(45))) from sqlite_master limit 1 offset %d)" % i)
    print(i, t)
