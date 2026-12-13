import json, sys, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

def get(path, **kw):
    r = S.get(BASE + path, timeout=25, **kw)
    return r

def jget(path, **kw):
    r = get(path, **kw)
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, r.text[:500]

def show(label, path, **kw):
    st, body = jget(path, **kw)
    print(f"--- {label} [{st}] {path}")
    print(json.dumps(body, ensure_ascii=False)[:1200])

if __name__ == "__main__":
    b = "/lp-json/lp/v2"
    for p in sys.argv[1:]:
        show(p, p if p.startswith("/") else b + p)
