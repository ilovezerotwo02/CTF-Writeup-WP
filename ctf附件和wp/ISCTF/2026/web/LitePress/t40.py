# -*- coding: utf-8 -*-
"""Definitive handler<->request pairing map. Each route returns a unique fingerprint."""
import json, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
API = "/lp-json/lp/v2"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

P = {"path": API + "/ping?echo=PFPING"}
Q = {"path": API + "/ping?echo=QQPING"}
T = {"path": API + "/tags"}
S_ = {"path": API + "/search?q=zzzz"}
A_ = {"path": API + "/posts"}
R = {"path": API + "/archive?year=2026"}
ADM = {"path": API + "/admin/options"}
STA = {"path": API + "/admin/stats"}
X = {"path": "garbage"}          # parse failure
Y = {"path": API + "/nope"}      # valid parse, no route


def fp(body):
    if isinstance(body, dict):
        if "message" in body:
            return "PING(" + str(body["message"]) + ")"
        if body.get("code") == "parse_path_failed":
            return "PARSE_FAIL"
        if body.get("code") == "rest_forbidden":
            return "FORBIDDEN"
        if body.get("code") == "rest_no_route":
            return "NO_ROUTE"
        if body.get("code") == "rest_no_handler":
            return "NO_HANDLER"
        return json.dumps(body, ensure_ascii=False)[:80]
    if isinstance(body, list):
        if len(body) == 6 and isinstance(body[0], dict) and "title" in body[0]:
            return "LIST6"
        if body == []:
            return "EMPTY"
        return "LIST%d" % len(body)
    return str(body)[:80]


def run(reqs, label):
    r = S.post(BASE + API + "/batch", json={"requests": reqs}, timeout=25)
    try:
        j = r.json()
    except Exception:
        print("%-30s RAW %s" % (label, " ".join(r.text.split())[:200]))
        return
    parts = []
    for resp in j.get("responses", []):
        parts.append("%s=>%s" % (resp.get("status"), fp(resp.get("body"))))
    names = []
    for q in reqs:
        names.append(q.get("path", "").replace(API, ""))
    print("%-30s %s" % (label, " | ".join("%s:%s" % (n, p) for n, p in zip(names, parts))))


cases = [
    ([P], "P"),
    ([X], "X"),
    ([Y], "Y"),
    ([X, P], "X,P"),
    ([X, T], "X,T"),
    ([X, R], "X,R"),
    ([P, X], "P,X"),
    ([T, X], "T,X"),
    ([X, P, R], "X,P,R"),
    ([X, R, P], "X,R,P"),
    ([X, T, R], "X,T,R"),
    ([P, X, R], "P,X,R"),
    ([P, R, X], "P,R,X"),
    ([Y, P], "Y,P"),
    ([Y, T, R], "Y,T,R"),
    ([X, X, P], "X,X,P"),
    ([X, X, T, R], "X,X,T,R"),
    ([X, ADM], "X,ADM"),
    ([X, STA], "X,STA"),
    ([ADM, X], "ADM,X"),
    ([X, P, ADM], "X,P,ADM"),
    ([X, ADM, P], "X,ADM,P"),
    ([P, X, ADM], "P,X,ADM"),
    ([ADM, P, X], "ADM,P,X"),
    ([X, T, ADM], "X,T,ADM"),
]
for reqs, lab in cases:
    run(reqs, lab)
