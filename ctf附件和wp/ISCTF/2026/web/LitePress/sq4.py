# -*- coding: utf-8 -*-
from sq import scalar


def d(expr):
    h = scalar("hex(%s)" % expr)
    if h.startswith("<ERR") or h.startswith("<none"):
        return h
    try:
        return bytes.fromhex(h).decode("utf-8", "replace")
    except Exception:
        return "<raw:%s>" % h


for i in range(6):
    print("=" * 70)
    print("id      :", scalar("(select id from posts limit 1 offset %d)" % i))
    print("title   :", d("(select title from posts limit 1 offset %d)" % i))
    print("slug    :", d("(select slug from posts limit 1 offset %d)" % i))
    print("author  :", d("(select author from posts limit 1 offset %d)" % i))
    print("tags    :", d("(select tags from posts limit 1 offset %d)" % i))
    print("created :", d("(select created_at from posts limit 1 offset %d)" % i))
    print("content :")
    print(d("(select content from posts limit 1 offset %d)" % i))
