import re, sys
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, B

sess, csrf = login()
js = sess.get(B + "/static/js/main.js", timeout=20).text
i = js.find("data.internal")
if i < 0: i = js.find(".internal")
print(js[max(0,i-900):i+700])
