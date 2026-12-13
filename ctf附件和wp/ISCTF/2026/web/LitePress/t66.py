# -*- coding: utf-8 -*-
import json, requests
B = "http://110.42.47.164:32092"
ADM = "/lp-json/lp/v2/admin/options"
STA = "/lp-json/lp/v2/admin/stats"
PING = "/lp-json/lp/v2/ping"
TAGS = "/lp-json/lp/v2/tags"
POSTS = "/lp-json/lp/v2/posts"
S = requests.Session(); S.headers.update({"Connection": "close"})

def fp(b):
    if not isinstance(b, str):
        b = json.dumps(b, ensure_ascii=False)
    if "pong" in b: return "PONG"
    if "rest_forbidden" in b: return "403"
    if "parse_path_failed" in b: return "400"
    if "rest_no_handler" in b: return "500"
    if "rest_no_route" in b: return "404"
    if b.strip().startswith("["): return "LIST%s" % b.count('"id"')
    return b[:40].replace("\n", " ")

def batch(obj, note=""):
    try:
        r = S.post(B + "/lp-json/lp/v2/batch", data=json.dumps(obj), timeout=20,
                   headers={"Content-Type": "application/json"})
        j = json.loads(r.text)
        print("%-34s -> %s" % (note, " | ".join(fp(x.get("body")) for x in j.get("responses", []))))
    except Exception as e:
        print("%-34s -> EXC %s" % (note, e))

print("=== array form matrix")
batch({"requests": [{"path": "bad"}, {"path": ADM}, {"path": PING}]}, "[bad,ADM,PING]")
batch({"requests": [{"path": "bad"}, {"path": PING}, {"path": ADM}]}, "[bad,PING,ADM]")
batch({"requests": [{"path": "bad"}, {"path": ADM}, {"path": TAGS}]}, "[bad,ADM,TAGS]")
batch({"requests": [{"path": "bad"}, {"path": STA}, {"path": PING}]}, "[bad,STA,PING]")
batch({"requests": [{"path": "bad"}, {"path": ADM}]}, "[bad,ADM]")
batch({"requests": [{"path": "bad"}, {"path": ADM}, {"path": ADM}]}, "[bad,ADM,ADM]")
batch({"requests": [{"path": ADM}, {"path": PING}]}, "[ADM,PING]")
batch({"requests": [{"path": PING}, {"path": ADM}]}, "[PING,ADM]")

print()
print("=== object form with explicit keys")
batch({"requests": {"0": {"path": PING}, "1": {"path": ADM}}}, '{"0":PING,"1":ADM}')
batch({"requests": {"0": {"path": ADM}, "1": {"path": PING}}}, '{"0":ADM,"1":PING}')
batch({"requests": {"1": {"path": PING}}}, '{"1":PING} (hole at 0)')
batch({"requests": {"5": {"path": PING}}}, '{"5":PING}')
batch({"requests": {"1": {"path": ADM}, "0": {"path": PING}}}, '{"1":ADM,"0":PING}')
batch({"requests": {"0": {"path": "bad"}, "1": {"path": ADM}, "2": {"path": PING}}}, 'obj X,ADM,PING')
batch({"requests": {"1": {"path": ADM}, "2": {"path": PING}}}, 'obj hole0, ADM, PING')
batch({"requests": {"0": {"path": PING}, "2": {"path": ADM}}}, 'obj PING, hole1, ADM')
