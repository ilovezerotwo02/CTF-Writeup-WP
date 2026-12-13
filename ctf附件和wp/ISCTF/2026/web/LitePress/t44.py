# -*- coding: utf-8 -*-
"""Contact form recon + injection (potential INSERT SQLi)."""
import re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

r = S.get(BASE + "/contact", timeout=20)
t = r.text
t2 = re.sub(r"<style[^>]*>.*?</style>", "", t, flags=re.S)
t2 = re.sub(r"<script[^>]*>.*?</script>", "", t2, flags=re.S)
m = re.search(r"<main.*?</main>", t2, flags=re.S)
print("=== /contact main")
print(m.group(0) if m else t2[:2000])
print()
print("=== form elements")
for mm in re.finditer(r"<form[^>]*>|<input[^>]*>|<textarea[^>]*>|<button[^>]*>|<select[^>]*>", t):
    print(mm.group(0))


def post(data, label):
    s = requests.Session()
    s.headers.update({"User-Agent": "Mozilla/5.0"})
    r = s.post(BASE + "/contact", data=data, timeout=20)
    tt = re.sub(r"<style[^>]*>.*?</style>", "", r.text, flags=re.S)
    mm = re.search(r"<main.*?</main>", tt, flags=re.S)
    body = " ".join((mm.group(0) if mm else tt).split())
    print("%-40s %s | %s" % (label, r.status_code, body[:400]))


print()
print("=== submit attempts")
post({"nickname": "t1", "body": "hello"}, "nickname/body")
post({"name": "t1", "content": "hello"}, "name/content")
post({"author": "t1", "body": "hello"}, "author/body")
post({"nick": "t1", "message": "hello"}, "nick/message")
post({"nickname": "t1", "body": "hello", "submit": "1"}, "with submit")
