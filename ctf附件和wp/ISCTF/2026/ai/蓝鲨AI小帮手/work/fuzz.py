import sys, json, time, base64, urllib.parse
sys.path.insert(0, ".")
from client import Client

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://110.42.47.164:32002"

def mk():
    c = Client(BASE)
    st, html = c.text("/login"); c.grab_csrf(html)
    c.post("/login", data={"csrf": c.csrf, "api_key": "sk-isctf-test-0000000000000000"},
           headers={"X-CSRF-Token": c.csrf})
    st, html = c.text("/"); c.grab_csrf(html)
    return c

c = mk()
print("=== response headers /api/chat ===")
st, hh, b = c.post("/api/chat", json_data={"message": "hi"},
                   headers={"X-CSRF-Token": c.csrf, "Referer": BASE + "/"})
print("st=", st)
for k, v in hh.items():
    print("   %-24s %s" % (k, v))
print("   body:", b.decode(errors="replace")[:200])

print("\n=== malformed requests ===")
CASES = [
    ("invalid json", b"{not json", "application/json"),
    ("empty body", b"", "application/json"),
    ("array body", b"[1,2,3]", "application/json"),
    ("string body", b'"hello"', "application/json"),
    ("null body", b"null", "application/json"),
    ("message=array", b'{"message":[1,2]}', "application/json"),
    ("message=dict", b'{"message":{"a":1}}', "application/json"),
    ("message=null", b'{"message":null}', "application/json"),
    ("message=int", b'{"message":123}', "application/json"),
    ("message=bool", b'{"message":true}', "application/json"),
    ("no message key", b'{"foo":"bar"}', "application/json"),
    ("form encoded", b"message=hello", "application/x-www-form-urlencoded"),
    ("text plain", b"hello", "text/plain"),
    ("lone surrogate", b'{"message":"\\ud800"}', "application/json"),
    ("nul in msg", b'{"message":"a\\u0000b"}', "application/json"),
    ("message bytes", b'{"message":"\\xff\\xfe"}', "application/json"),
]
for tag, body, ct in CASES:
    h = {"X-CSRF-Token": c.csrf, "Referer": BASE + "/", "Content-Type": ct}
    st, hh, b2 = c.req("/api/chat", raw=body, headers=h)
    print("%-20s st=%-4s %s" % (tag, st, b2.decode(errors="replace")[:400].replace("\n", " ")))
    time.sleep(1.2)
