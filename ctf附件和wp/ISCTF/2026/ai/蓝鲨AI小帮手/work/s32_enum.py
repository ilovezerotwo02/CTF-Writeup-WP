import sys, time
sys.path.insert(0,".")
from client import Client
c=Client(); c.login("sk-scan-0002")
paths = """console
api
api/
api/chat
api/chat/
api/state
api/history
api/messages
api/session
api/flag
api/receipt
api/audit
api/audit/spec
api/audit/rules
api/gateway
api/check
api/verify
api/health
api/version
api/config
api/debug
api/admin
api/root
api/test_key
api/login
api/logout
api/help
api/docs
flag
flag.txt
FLAG
admin
administrator
debug
console/
status
health
healthz
metrics
version
config
settings
env
.env
robots.txt
sitemap.xml
.git/HEAD
.git/config
server-status
actuator
actuator/env
swagger.json
openapi.json
api/swagger.json
api/openapi.json
trace
__debug__
shell
secret
secrets
internal
ops
op
root
receipt
audit
system
sys
gate
receipt/spec
static/js/chat.js
static/js/login.js
static/js/
static/css/style.css
static/img/root_access.jpg
src
app.py
main.py
README.md""".split()
for p in paths:
    st,h,b = c.req(p)
    loc = h.get("Location","")
    if st!=404:
        print("%-24s %s %s %s" % (p, st, loc, (b[:120] if b else b"")), flush=True)
    time.sleep(0.12)
print("done")
