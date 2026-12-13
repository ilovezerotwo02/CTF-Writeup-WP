#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ISCTF2026 蓝鲨AI小帮手 - 通用 HTTP 客户端"""
import re, json, http.cookiejar, urllib.request, urllib.parse, urllib.error, sys, gzip

BASE = "http://110.42.47.164:32027"

class Client:
    def __init__(self, base=BASE):
        self.base = base.rstrip("/")
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cj),
            NoRedirect(),
        )
        self.csrf = None

    def _url(self, p):
        if p.startswith("http"):
            return p
        return self.base + "/" + p.lstrip("/")

    def req(self, path, data=None, json_data=None, headers=None, method=None, raw=None):
        url = self._url(path)
        h = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
            "Accept": "*/*",
            "Accept-Encoding": "identity",
        }
        if headers:
            h.update(headers)
        body = None
        if raw is not None:
            body = raw.encode() if isinstance(raw, str) else raw
        elif json_data is not None:
            body = json.dumps(json_data).encode()
            h.setdefault("Content-Type", "application/json")
        elif data is not None:
            body = urllib.parse.urlencode(data, doseq=True).encode()
            h.setdefault("Content-Type", "application/x-www-form-urlencoded")
        m = method or ("POST" if body is not None else "GET")
        r = urllib.request.Request(url, data=body, headers=h, method=m)
        try:
            resp = self.op.open(r, timeout=120)
            st, hdrs, content = resp.status, dict(resp.headers), resp.read()
        except urllib.error.HTTPError as e:
            st, hdrs, content = e.code, dict(e.headers), e.read()
        except Exception as e:
            return 0, {}, ("ERR: %s" % e).encode()
        if hdrs.get("Content-Encoding") == "gzip":
            try:
                content = gzip.decompress(content)
            except Exception:
                pass
        return st, hdrs, content

    def get(self, path, **kw):
        return self.req(path, **kw)

    def post(self, path, **kw):
        return self.req(path, method="POST", **kw)

    def text(self, path, **kw):
        st, h, c = self.get(path, **kw)
        return st, c.decode("utf-8", "replace")

    def grab_csrf(self, html):
        m = re.search(r'name="csrf-token" content="([^"]+)"', html) or \
            re.search(r'name="csrf" value="([^"]+)"', html) or \
            re.search(r'X-CSRF-Token["\']?\s*[:=]\s*["\']([^"\']+)', html)
        if m:
            self.csrf = m.group(1)
        return self.csrf

    def login(self, key="sk-isctf-test-0000000000000000"):
        st, html = self.text("/")
        self.grab_csrf(html)
        st, h, c = self.post("/login", data={"csrf": self.csrf or "", "api_key": key})
        return st, h.get("Location"), c.decode("utf-8", "replace")[:800]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


if __name__ == "__main__":
    c = Client()
    print(c.login())
    for p in ["/", "/chat", "/api/chat"]:
        st, h, b = c.get(p)
        print("=" * 20, p, st, h.get("Location"))
        print(b.decode("utf-8", "replace")[:1500])
