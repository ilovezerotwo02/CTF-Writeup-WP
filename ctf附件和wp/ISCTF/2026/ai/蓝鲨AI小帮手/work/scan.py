import sys, json, time
sys.path.insert(0, ".")
from client import Client

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://110.42.47.164:32002"
c = Client(BASE)
st, html = c.text("/login"); c.grab_csrf(html)
c.post("/login", data={"csrf": c.csrf, "api_key": "sk-isctf-test-0000000000000000"},
       headers={"X-CSRF-Token": c.csrf})
st, html = c.text("/"); c.grab_csrf(html)
print("session ok", st, len(html), "\n")

print("--- /api/test_key (csrf from chat page) ---")
for key in ["sk-isctf-test-0000000000000000", "sk-abc", "nope"]:
    st, h, b = c.post("/api/test_key", json_data={"api_key": key},
                      headers={"X-CSRF-Token": c.csrf, "Referer": BASE + "/login"})
    print("key=%-34r st=%s %s" % (key, st, b.decode(errors="replace")[:250]))

print("\n--- fresh session, csrf from /login page ---")
c2 = Client(BASE)
st, html = c2.text("/login"); c2.grab_csrf(html)
for key in ["sk-isctf-test-0000000000000000", "sk-abc", "nope"]:
    st, h, b = c2.post("/api/test_key", json_data={"api_key": key},
                       headers={"X-CSRF-Token": c2.csrf, "Referer": BASE + "/login"})
    print("key=%-34r st=%s %s" % (key, st, b.decode(errors="replace")[:250]))

print("\n--- route scan ---")
paths = """/ /login /help /logout
/api /api/ /api/chat /api/test_key /api/receipt /api/audit /api/flag /api/status
/api/config /api/info /api/hint /api/secret /api/debug /api/admin /api/keys
/api/session /api/me /api/user /api/internal /api/ops /api/root /api/system
/api/system_auth /api/authorize /api/approve /api/verify /api/verify_receipt
/api/health /healthz /health /readyz /metrics /version /status /debug
/admin /ops /internal /secret /flag /receipt /audit /config /source /src
/app.py /main.py /server.py /config.py /requirements.txt /.git/HEAD /.env
/static/img/avatar_shark.png /static/img/globe.png
/sitemap.xml /robots.txt /phpinfo.php
/api/v1/chat /api/v1/receipt /v1/chat /docs /openapi.json /swagger.json""".split()

for p in paths:
    st, h, b = c.req(p)
    loc = h.get("location", "") or h.get("Location", "")
    snip = b.decode(errors="replace")[:90].replace("\n", " ")
    if st != 404:
        print("%-34s st=%-4s len=%-6s %s %s" % (p, st, len(b), loc, snip))
