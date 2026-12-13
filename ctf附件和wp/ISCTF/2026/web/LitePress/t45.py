# -*- coding: utf-8 -*-
"""Contact form: proper field names, then injection probes."""
import re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"


def post(data, label, show=400):
    s = requests.Session()
    s.headers.update({"User-Agent": "Mozilla/5.0"})
    r = s.post(BASE + "/contact", data=data, timeout=20)
    tt = re.sub(r"<style[^>]*>.*?</style>", "", r.text, flags=re.S)
    tt = re.sub(r"<script[^>]*>.*?</script>", "", tt, flags=re.S)
    mm = re.search(r"<main.*?</main>", tt, flags=re.S)
    body = " ".join((mm.group(0) if mm else tt).split())
    body = re.sub(r"<form.*?</form>", "[FORM]", body, flags=re.S)
    print("%-44s %s | %s" % (label, r.status_code, body[:show]))
    return r


print("=== normal submit")
post({"contact_name": "tester01", "contact_msg": "hello from recon"}, "normal")

print()
print("=== count check via /stats")
s = requests.Session()
r = s.get(BASE + "/stats", timeout=20)
t = re.sub(r"<[^>]+>", " ", r.text)
print(" ".join(t.split())[:300])

print()
print("=== injection probes")
probes = [
    ("contact_name", "a'"),
    ("contact_name", "a''"),
    ("contact_name", 'a"'),
    ("contact_msg", "x'"),
    ("contact_msg", "x''"),
    ("contact_msg", 'x"'),
    ("contact_name", "a'||(select 1)||'"),
]
for f, v in probes:
    d = {"contact_name": "n1", "contact_msg": "m1"}
    d[f] = v
    post(d, f + "=" + repr(v))

print()
print("=== array types")
post({"contact_name[]": "a", "contact_msg": "m"}, "name[]")
post({"contact_name": "a", "contact_msg[]": "m"}, "msg[]")
