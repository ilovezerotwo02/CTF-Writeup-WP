import sys, json
sys.path.insert(0, ".")
from client import Client

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://110.42.47.164:32002"
c = Client(BASE)
st, html = c.text("/login"); c.grab_csrf(html)
c.post("/login", data={"csrf": c.csrf, "api_key": "sk-isctf-test-0000000000000000"},
       headers={"X-CSRF-Token": c.csrf})
st, html = c.text("/"); c.grab_csrf(html)
print("login st=", st, "len=", len(html))

for p in ["/static/js/chat.js", "/static/js/login.js", "/static/js/main.js", "/static/js/app.js",
          "/static/css/style.css", "/robots.txt", "/favicon.ico"]:
    st, body = c.text(p)
    print("\n===== %s  st=%s len=%s" % (p, st, len(body) if isinstance(body, str) else -1))
    if st == 200 and isinstance(body, str) and len(body) < 20000:
        print(body)
