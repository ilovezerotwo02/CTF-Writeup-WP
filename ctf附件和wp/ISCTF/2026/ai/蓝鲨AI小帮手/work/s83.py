import sys, json, time
sys.path.insert(0, ".")
from chatlib import mk
from client import Client

c = mk()
tests = [
    ("list", {"message": ["a"]}),
    ("dict", {"message": {"a": 1}}),
    ("int", {"message": 123}),
    ("null", {"message": None}),
    ("bool", {"message": True}),
    ("nested", {"message": {"__proto__": {"x": 1}}}),
]
for name, body in tests:
    st, h, b = c.req("/api/chat", json_data=body, headers={"X-CSRF-Token": c.csrf})
    print("%-8s %s %s" % (name, st, b[:300]))
print()
# query params / debug
for q in ["?debug=1", "?trace=1", "?raw=1"]:
    st, h, b = c.req("/api/chat" + q, json_data={"message": "hi"}, headers={"X-CSRF-Token": c.csrf})
    print("q%-10s %s %s" % (q, st, b[:200]))
print()
# bad utf8
st, h, b = c.req("/api/chat", raw=b'{"message": "\xff\xfe"}', headers={"X-CSRF-Token": c.csrf, "Content-Type": "application/json"})
print("badutf8", st, b[:300])
