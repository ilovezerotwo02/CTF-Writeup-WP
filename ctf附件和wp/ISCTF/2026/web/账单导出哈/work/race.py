import http.client, urllib.parse, threading, time, json, sys, re

HOST = "110.42.47.164"
PORT = 32200

def raw_post(path, body, cookie=None, timeout=30):
    if isinstance(body, dict):
        body = urllib.parse.urlencode(body)
    b = body.encode()
    h = {
        "Host": f"{HOST}:{PORT}",
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/x-www-form-urlencoded",
        "Content-Length": str(len(b)),
        "Connection": "close",
    }
    if cookie:
        h["Cookie"] = cookie
    c = http.client.HTTPConnection(HOST, PORT, timeout=timeout)
    c.request("POST", path, body=b, headers=h)
    r = c.getresponse()
    data = r.read()
    hdrs = dict(r.getheaders())
    c.close()
    return r.status, hdrs, data

def raw_get(path, cookie=None, timeout=30):
    h = {"Host": f"{HOST}:{PORT}", "User-Agent": "Mozilla/5.0", "Connection": "close"}
    if cookie:
        h["Cookie"] = cookie
    c = http.client.HTTPConnection(HOST, PORT, timeout=timeout)
    c.request("GET", path, headers=h)
    r = c.getresponse()
    data = r.read()
    hdrs = dict(r.getheaders())
    c.close()
    return r.status, hdrs, data

def txt(b):
    return b.decode("utf-8", "replace")
