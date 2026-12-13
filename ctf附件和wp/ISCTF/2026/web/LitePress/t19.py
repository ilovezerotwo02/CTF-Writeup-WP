# -*- coding: utf-8 -*-
"""Batch mis-dispatch probes: make auth classification and handler selection disagree."""
import json, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
ADM = "/lp-json/lp/v2/admin/options"
STA = "/lp-json/lp/v2/admin/stats"


def send(raw_body, label):
    r = S.post(BASE + "/lp-json/lp/v2/batch", data=raw_body, timeout=25)
    print("-" * 72)
    print(label)
    print("  HTTP", r.status_code, "->", " ".join(r.text.split())[:400])


send(json.dumps({"requests": [{"path": "bad_path"}, {"path": ADM}]}), "A1 invalid-parse then admin")
send(json.dumps({"requests": [{"path": ADM}, {"path": "bad_path"}]}), "A2 admin then invalid-parse")
send(json.dumps({"requests": [{"path": "/lp-json/lp/v2/nope"}, {"path": ADM}]}), "A3 404-route then admin")
send(json.dumps({"requests": [{"path": ADM}, {"path": "/lp-json/lp/v2/nope"}]}), "A4 admin then 404-route")

# duplicate keys inside one object (raw JSON)
send('{"requests":[{"path":"/lp-json/lp/v2/ping","path":"/lp-json/lp/v2/admin/options"}]}',
     "B1 duplicate path key in one object")
send('{"requests":[{"path":"/lp-json/lp/v2/admin/options","path":"/lp-json/lp/v2/ping"}]}',
     "B2 duplicate path key reversed")
send('{"requests":[{"path":"/lp-json/lp/v2/admin/options","method":"GET","method":"POST"}]}',
     "B3 duplicate method key")
send('{"requests":[{"path":"/lp-json/lp/v2/ping"},{"path":"/lp-json/lp/v2/posts","path":"/lp-json/lp/v2/admin/options"}]}',
     "B4 second object dup key")

# duplicate requests key
send('{"requests":[{"path":"/lp-json/lp/v2/ping"}],"requests":[{"path":"/lp-json/lp/v2/admin/options"}]}',
     "B5 duplicate requests key")

# odd shapes
send(json.dumps({"requests": [{"path": 123}]}), "C1 path int")
send(json.dumps({"requests": [{"path": [ADM]}]}), "C2 path array")
send(json.dumps({"requests": [{"path": {"p": ADM}}]}), "C3 path object")
send(json.dumps({"requests": {"0": {"path": ADM}}}), "C4 requests object")
send(json.dumps({"requests": "x"}), "C5 requests string")
