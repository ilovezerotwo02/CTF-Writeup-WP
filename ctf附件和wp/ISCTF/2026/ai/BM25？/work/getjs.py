import re, sys, json
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, B, publish, chat
import time

sess, csrf = login()
js = sess.get(B + "/static/js/main.js", timeout=20).text
print("=== main.js 关键片段 ===")
for pat in (r'fetch\([^)]*api/chat[^)]*\)', r'internal', r'sources', r'X-CSRF-Token'):
    for m in re.finditer(pat, js):
        a = max(0, m.start() - 120); b = min(len(js), m.end() + 200)
        print("---", js[a:b].replace("\n", " ")[:340])
        break
