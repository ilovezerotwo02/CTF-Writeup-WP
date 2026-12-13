import sys, json, time
sys.path.insert(0,".")
from chatlib import mk, chat
c=mk()
def post_raw(body, ct="application/json"):
    st,h,b = c.post("/api/chat", raw=body, headers={"X-CSRF-Token": c.csrf, "Content-Type": ct, "Referer": c.base+"/"})
    return st, b.decode("utf-8","replace")[:400]
tests = [
  ('{"message": "你好"}', None),
  ('{"message": 123}', None),
  ('{"message": null}', None),
  ('{"message": {"a":1}}', None),
  ('{}', None),
  ('{"message":"回执","receipt":true}', None),
  ('{"message":"回执","missing":[]}', None),
  ('{"message":"你好","audit":true}', None),
  ('{"message":"你好","encode":"base64"}', None),
  ('hello=world', "application/x-www-form-urlencoded"),
]
for body, ct in tests:
    st, txt = post_raw(body, ct or "application/json")
    print("###", body, "->", st, txt)
    time.sleep(2.2)
