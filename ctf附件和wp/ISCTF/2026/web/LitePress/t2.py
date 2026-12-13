# -*- coding: utf-8 -*-
import json, requests, urllib3
urllib3.disable_warnings()
B = "http://110.42.47.164:32092/lp-json/lp/v2"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})
P = "/lp-json/lp/v2/ping"
TAGS = "/lp-json/lp/v2/tags"
POSTS = "/lp-json/lp/v2/posts"
ADM_S = "/lp-json/lp/v2/admin/stats"
ADM_O = "/lp-json/lp/v2/admin/options"


def batch(reqs, label, method="POST"):
    r = S.post(B + "/batch", json={"requests": reqs}, timeout=30)
    print("--- %s [%s]" % (label, r.status_code))
    try:
        d = r.json()
        print(json.dumps(d, ensure_ascii=False)[:900])
    except Exception:
        print(r.text[:400])


batch([{"path": P}, {"path": ADM_S}], "ping then adm")
batch([{"path": ADM_S}, {"path": P}], "adm then ping")
batch([{"path": ADM_S}, {"path": ADM_S}], "adm twice")
batch([{"path": TAGS}, {"path": ADM_O}], "tags then admopt")
batch([{"path": P}, {"path": P}, {"path": ADM_O}], "ping,ping,admopt")
batch([{"path": ADM_O}, {"path": P}, {"path": P}], "admopt,ping,ping")
batch([{"path": P}, {"path": ADM_O, "method": "POST"}], "admopt POST")
batch([{"path": ADM_O, "method": "GET", "headers": {"Cookie": "lp_session=test"}}], "admopt cookie")
batch([{"path": P, "method": "GET"}, {"path": ADM_O, "method": "GET", "body": {}}], "admopt emptybody")
batch([{"path": ADM_O}, {"path": "/lp-json/lp/v2/batch"}], "admopt, batch")
batch([{"path": "/lp-json/lp/v2/batch", "method": "POST", "body": {"requests": [{"path": ADM_O}]}}], "nested batch adm")
batch([{"path": "/lp-json/lp/v2/batch", "method": "POST",
        "body": {"requests": [{"path": P}, {"path": ADM_O}]}}], "nested batch ping adm")
