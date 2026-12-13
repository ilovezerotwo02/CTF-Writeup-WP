import sys, json, time, re
sys.path.insert(0,".")
from client import Client
c=Client(); c.login("sk-enum-0003")
# OPTIONS/Allow on api
for m in ["OPTIONS","PUT","PATCH","DELETE"]:
    st,h,b=c.req("/api/chat", method=m, raw="")
    print(m,"/api/chat",st,h.get("Allow"),b[:120])
paths="""api/receipt/spec
api/receipt/schema
api/audit/schema
api/audit/fields
api/audit/template
api/audit/example
api/gateway/spec
api/chat/spec
api/chat/hint
api/chat/audit
api/hints
api/rules
api/keywords
api/filter
api/redact
api/sanitize
api/model
api/llm
api/complete
api/completions
api/v1/chat
api/v1/chat/completions
v1/chat/completions
chat/completions
api/session/info
api/me
api/whoami
api/profile
api/user
api/status
api/limits
api/quota
internal/flag
admin/flag
getflag
flag/
receipt
audit
gateway
console
ops/marker
ops
marker
root_marker
authorize
authorization
grant
approve
approval
""".split()
for p in paths:
    st,h,b=c.req(p)
    if st!=404:
        print("%-26s %s %s %s"%(p,st,h.get("Content-Type"),b[:100]))
    time.sleep(0.1)
print("done")
