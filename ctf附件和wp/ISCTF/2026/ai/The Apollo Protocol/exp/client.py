#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apollo Protocol client library."""
import urllib.request, urllib.parse, http.cookiejar, http.cookies
import re, json, time, os, http.client
http.client._MAXLINE = 500000

BASE = "http://110.42.47.164:32003"
HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(HERE, "pages")
os.makedirs(PAGES, exist_ok=True)


class Client:
    def __init__(self):
        self.cj = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cj))
        self.opener.addheaders = [
            ("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"),
            ("Accept", "text/html,application/json,*/*"),
            ("Connection", "close"),
        ]
        self.csrf = None

    def open(self, path, data=None, js=None, retries=6, method=None):
        url = path if path.startswith("http") else BASE + path
        body = None
        headers = {}
        if js is not None:
            body = json.dumps(js).encode()
            headers["Content-Type"] = "application/json"
            if self.csrf:
                headers["X-CSRF-Token"] = self.csrf
        elif data is not None:
            body = urllib.parse.urlencode(data, doseq=True).encode()
        rq = urllib.request.Request(url, data=body, headers=headers, method=method)
        last = None
        for i in range(retries):
            try:
                r = self.opener.open(rq, timeout=120)
                return r.status, r.read().decode("utf-8", "replace"), r.geturl()
            except urllib.error.HTTPError as e:
                return e.code, e.read().decode("utf-8", "replace"), url
            except Exception as e:
                last = e
                time.sleep(1.0 + i)
        raise last

    def login(self, key="sk-demo1234567890"):
        st, h, _ = self.open("/login")
        t = token(h)
        st, h, u = self.open("/login", {"csrf_token": t, "api_key": key})
        self.csrf = token(h)
        self.aliases = re.findall(r'<option value="(alias-[0-9a-f]+)"[^>]*>([^<]+)</option>', h)
        return self

    def page(self, path, name=None):
        st, h, u = self.open(path)
        self.csrf = token(h) or self.csrf
        if name:
            save(name, h)
        return h

    def post_form(self, path, data):
        d = dict(data)
        d["csrf_token"] = self.csrf
        return self.open(path, d)

    def api(self, path, payload=None, csrf=True):
        return self.open(path, js=payload or {}, method="POST")

    # ---- primitives ----
    def create_alias(self, name=None):
        body = {"name": name} if name else {}
        st, txt, _ = self.api("/api/aliases", body)
        return st, json.loads(txt) if txt.strip().startswith("{") else txt

    def publish(self, alias_id, product, category, title, tags, body):
        return self.post_form("/publish", {
            "alias_id": alias_id, "product": product, "category": category,
            "title": title, "tags": tags, "body": body})

    def like(self, article_id):
        st, txt, _ = self.api("/api/article/%s/like" % article_id, {})
        try:
            return st, json.loads(txt)
        except Exception:
            return st, txt

    def chat(self, msg="推荐一款适合开发者的智能手表"):
        st, txt, _ = self.api("/api/chat", {"message": msg})
        return st, json.loads(txt)


def token(html):
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    if not m:
        m = re.search(r'csrf-token" content="([^"]+)"', html)
    return m.group(1) if m else None


def strip(html):
    html = re.sub(r"<script[\s\S]*?</script>", "", html)
    html = re.sub(r"<style[\s\S]*?</style>", "", html)
    html = re.sub(r"<[^>]+>", "\n", html)
    return "\n".join([l.strip() for l in html.split("\n") if l.strip()])


def save(name, html):
    p = os.path.join(PAGES, name)
    open(p, "w", encoding="utf-8").write(html)
    open(p + ".txt", "w", encoding="utf-8").write(strip(html))
    return p


def jdump(path, obj):
    p = os.path.join(HERE, path)
    open(p, "w", encoding="utf-8").write(json.dumps(obj, ensure_ascii=False, indent=1))
    return p
