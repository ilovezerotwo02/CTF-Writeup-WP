#!/usr/bin/env python3
"""seedsrv.py -- the service is STILL ONLINE and the hint gave a 32-bit seed.
We already proved query-string and JSON-body seed are ignored.  What we never
tried: the seed in HTTP HEADERS / COOKIE / as session_id / as path segment.

A successful unlock must show up as one of:
  * a different wav_size in /api/start
  * a payload that differs from the known-good baseline
  * a non-404 answer to an undocumented path
"""
import urllib.request, urllib.error, json, hashlib, struct

HOST = "http://124.220.156.143:8000"
SEED_DEC = "1369949137"
SEED_HEX = "51a7c3d1"
SEED_HEX0 = "0x51a7c3d1"
SEED_UP = "51A7C3D1"
BASE_MD5 = None


def req(path, method="GET", data=None, headers=None, timeout=15):
    h = {"User-Agent": "Mozilla/5.0"}
    if headers:
        h.update(headers)
    r = urllib.request.Request(HOST + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read(), dict(resp.headers)
    except urllib.error.HTTPError as e:
        try:
            b = e.read()
        except Exception:
            b = b""
        return e.code, b, dict(e.headers or {})
    except Exception as e:
        return -1, repr(e).encode(), {}


def start(headers=None, path="/api/start"):
    st, b, _ = req(path, "POST", b"", headers)
    if st != 200:
        return st, None
    try:
        return st, json.loads(b)
    except Exception:
        return st, None


print("=" * 78)
print("0) baseline")
print("=" * 78)
st, m0 = start()
print("  baseline status=%s wav_size=%s sid=%s" % (st, m0["wav_size"], m0["session_id"]))
s0, b0, _ = req("/api/chunk/%s/0" % m0["session_id"])
BASE_MD5 = hashlib.md5(b0).hexdigest()
print("  baseline chunk0 len=%d md5=%s" % (len(b0), BASE_MD5))

HDRS = [
    ("X-Seed", SEED_DEC), ("X-Seed", SEED_HEX), ("X-Seed", SEED_UP),
    ("Seed", SEED_DEC), ("Seed", SEED_HEX),
    ("X-RNG-Seed", SEED_DEC), ("X-PRNG-Seed", SEED_DEC),
    ("X-Random-Seed", SEED_DEC), ("X-Session-Seed", SEED_DEC),
    ("X-Key", SEED_HEX), ("X-Token", SEED_HEX),
    ("Authorization", "Bearer " + SEED_HEX),
    ("Authorization", "Seed " + SEED_DEC),
    ("X-Admin", "1"), ("X-Debug", "1"),
    ("Cookie", "seed=" + SEED_DEC),
    ("Cookie", "seed=" + SEED_HEX),
    ("Cookie", "seed=0x" + SEED_HEX),
    ("Cookie", "session_seed=" + SEED_DEC),
    ("Cookie", "sess_seed=" + SEED_DEC),
    ("Cookie", "seed=%s; session=%s" % (SEED_DEC, SEED_DEC)),
]

print("\n" + "=" * 78)
print("1) seed in headers / cookie -> does /api/start change at all?")
print("=" * 78)
hits = []
for k, v in HDRS:
    st, m = start({k: v})
    if m is None:
        print("  %-22s = %-22s status=%s (non-200)" % (k, v[:22], st))
        continue
    same = (m["wav_size"] == m0["wav_size"])
    mark = "" if same else "   <<< WAV SIZE CHANGED"
    print("  %-22s = %-22s status=%s wav_size=%s same_size=%s%s" %
          (k, v[:22], st, m["wav_size"], same, mark))
    if not same:
        hits.append((k, v, m))

print("\n" + "=" * 78)
print("2) seed as session_id / as path segment")
print("=" * 78)
for sid in [SEED_DEC, SEED_HEX, SEED_HEX0, SEED_UP, "0x" + SEED_UP]:
    for cid in ["0", "1"]:
        st, b, _ = req("/api/chunk/%s/%s" % (sid, cid))
        print("  /api/chunk/%-12s/%-2s -> status=%s len=%d" % (sid, cid, st, len(b)))

print("\n" + "=" * 78)
print("3) undocumented endpoints that might take the seed")
print("=" * 78)
PATHS = ["/api/seed", "/api/key", "/api/unlock", "/api/status", "/api/info",
         "/api/config", "/api/debug", "/api/flag", "/api/secret", "/api/hint",
         "/api/check", "/api/verify", "/api/decrypt", "/api/solve",
         "/api/chunks", "/api/manifest", "/api/list", "/api/files",
         "/flag", "/flag.txt", "/seed", "/key", "/admin", "/console"]
for p in PATHS:
    for meth in ("GET", "POST"):
        st, b, _ = req(p, meth, b"" if meth == "POST" else None)
        if st != 404:
            print("  %-4s %-16s -> status=%s len=%d  %r" % (meth, p, st, len(b), b[:120]))

print("\n" + "=" * 78)
print("4) do these same paths accept ?seed=")
print("=" * 78)
for p in ["/api/seed", "/api/key", "/api/unlock", "/flag", "/api/status"]:
    st, b, _ = req(p + "?seed=" + SEED_DEC)
    if st != 404:
        print("  GET %-18s ?seed -> status=%s len=%d %r" % (p, st, len(b), b[:120]))

print("\n" + "=" * 78)
print("5) verified: with seed header, is chunk0 payload still identical?")
print("=" * 78)
st, m = start({"X-Seed": SEED_DEC, "Cookie": "seed=" + SEED_DEC})
if m:
    st2, b2, _ = req("/api/chunk/%s/0" % m["session_id"],
                     headers={"X-Seed": SEED_DEC, "Cookie": "seed=" + SEED_DEC})
    print("  len=%d md5=%s  same_as_baseline=%s" %
          (len(b2), hashlib.md5(b2).hexdigest(), hashlib.md5(b2).hexdigest() == BASE_MD5))
print("\nWAV-SIZE-CHANGED HITS: %d" % len(hits))
