import re, sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, B
import requests

sess, csrf = login()
def txt(path):
    p = sess.get(B + path, timeout=20).text
    m = re.search(r'(?s)<article[^>]*>(.*?)</article>', p)
    t = m.group(1) if m else p
    t = re.sub(r'<script.*?</script>', '', t, flags=re.S)
    t = re.sub(r'<[^>]+>', '\n', t)
    t = re.sub(r'\n\s*\n+', '\n', t)
    return t.strip()

for pid in (16, 24):
    print("=" * 20 + " /article/%d " % pid + "=" * 20)
    print(txt("/article/%d" % pid))
    print()
