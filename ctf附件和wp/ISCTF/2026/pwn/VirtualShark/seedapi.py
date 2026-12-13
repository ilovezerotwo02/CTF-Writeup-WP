#!/usr/bin/env python3
"""seedapi.py -- is the seed a CLIENT-SUPPLIED parameter of /api/start?

The hint hands us a 32-bit seed 0x51A7C3D1 but that value appears nowhere in the
pcap and drives no PRNG we can find.  The service is still live.  The obvious
remaining reading:

    the client tells the server which seed to synthesise the audio from,
    and the pcap shows ONE session with SOME seed.
    => replaying /api/start with the hint's seed may return a DIFFERENT wav,
       presumably the one carrying the flag.

So: try every plausible way of passing a seed, and for each compare the response
(manifest, and the actual chunk bytes) against the known-good session.
"""
import urllib.request, urllib.error, json, hashlib, itertools, sys

HOST = "http://124.220.156.143:8000"
SEED = 0x51A7C3D1
SEED_FORMS = [str(SEED), hex(SEED), "%08x" % SEED, "%08X" % SEED,
              "0x%08X" % SEED, "0X%08X" % SEED, str(SEED & 0x7FFFFFFF),
              str(SEED - 0x100000000 if SEED > 0x7FFFFFFF else SEED)]


def req(url, method="GET", data=None, headers=None, timeout=15):
    h = {"User-Agent": "Mozilla/5.0"}
    if headers:
        h.update(headers)
    r = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        resp = urllib.request.urlopen(r, timeout=timeout)
        return resp.status, resp.read(), dict(resp.headers)
    except urllib.error.HTTPError as e:
        try:
            b = e.read()
        except Exception:
            b = b""
        return e.code, b, dict(e.headers or {})
    except Exception as e:
        return -1, repr(e).encode(), {}


# ---- baseline manifest ----
st, body, _ = req(HOST + "/api/start", "POST", b"", {"Content-Length": "0"})
print("baseline POST /api/start -> %s len=%s" % (st, len(body)))
base = json.loads(body)
BASE_SID = base["session_id"]
BASE_TID = base["transfer_id"]
BASE_ORDER = base["order"]
print("  sid=%s tid=%s order[:6]=%s" % (BASE_SID, BASE_TID, BASE_ORDER[:6]))
BASE_CHUNK0 = None
st, cb, _ = req("%s/api/chunk/%s/0" % (HOST, BASE_SID))
if st == 200:
    BASE_CHUNK0 = hashlib.md5(cb).hexdigest()
print("  chunk0 md5=%s len=%s" % (BASE_CHUNK0, len(cb)))
print("  baseline chunk0 md5 constant check:")
for _ in range(3):
    st2, b2, _ = req(HOST + "/api/start", "POST", b"")
    m2 = json.loads(b2)
    st3, c3, _ = req("%s/api/chunk/%s/0" % (HOST, m2["session_id"]))
    print("     new sid=%s chunk0 md5=%s (same=%s)" % (
        m2["session_id"], hashlib.md5(c3).hexdigest()[:12],
        hashlib.md5(c3).hexdigest() == BASE_CHUNK0))

print("\n" + "=" * 78)
print("A) seed as QUERY STRING on POST /api/start")
print("=" * 78)
cands = []
for key in ("seed", "s", "rng", "prng", "key", "salt", "nonce", "rand"):
    for val in SEED_FORMS:
        cands.append((key, val))
seen = set()
results = []
for key, val in cands:
    url = "%s/api/start?%s=%s" % (HOST, key, urllib.parse.quote(val))
    st, body, _ = req(url, "POST", b"")
    tag = "%s=%s" % (key, val)
    if st == 200 and body[:1] == b"{":
        try:
            m = json.loads(body)
            results.append((tag, st, len(body), m.get("session_id"),
                            m.get("transfer_id"), m.get("wav_size"),
                            tuple(m.get("order", [])[:6])))
            print("  %-22s 200 len=%-5s sid=%s tid=%s wav=%s ord=%s" %
                  (tag, len(body), m.get("session_id"), m.get("transfer_id"),
                   m.get("wav_size"), m.get("order", [])[:4]))
        except Exception as e:
            print("  %-22s 200 UNPARSEABLE %r" % (tag, body[:80]))
    else:
        print("  %-22s status=%s len=%s %r" % (tag, st, len(body), body[:60]))

print("\n" + "=" * 78)
print("B) seed in a JSON body")
print("=" * 78)
for key in ("seed", "s", "rng", "key", "nonce", "rand", "prng"):
    for val in (SEED, SEED & 0x7FFFFFFF, str(SEED), hex(SEED), "%08x" % SEED):
        payloads = [
            {key: val},
            {"seed": val},
            {"params": {key: val}},
            {"config": {key: val}},
        ]
        for pl in payloads:
            d = json.dumps(pl).encode()
            st, body, _ = req(HOST + "/api/start", "POST", d,
                              {"Content-Type": "application/json",
                               "Content-Length": str(len(d))})
            try:
                m = json.loads(body)
                sid, tid, ws = m.get("session_id"), m.get("transfer_id"), m.get("wav_size")
                o6 = tuple(m.get("order", [])[:4])
                print("  %-46s status=%s sid=%s tid=%s wav=%s ord=%s" %
                      (json.dumps(pl)[:45], st, sid, tid, ws, list(o6)))
            except Exception:
                print("  %-46s status=%s len=%s %r" %
                      (json.dumps(pl)[:45], st, len(body), body[:70]))

print("\n" + "=" * 78)
print("C) seed in headers")
print("=" * 78)
for hk in ("X-Seed", "X-Rng-Seed", "X-Random-Seed", "Seed", "X-Key", "X-Nonce",
           "X-Transfer-Seed", "X-Audio-Seed"):
    for val in ("0x51A7C3D1", "51A7C3D1", str(SEED), "%08x" % SEED):
        st, body, _ = req(HOST + "/api/start", "POST", b"", {hk: val})
        try:
            m = json.loads(body)
            print("  %-18s=%-12s status=%s sid=%s ord=%s" %
                  (hk, val, st, m.get("session_id"), m.get("order", [])[:4]))
        except Exception:
            print("  %-18s=%-12s status=%s len=%s %r" % (hk, val, st, len(body), body[:60]))

print("\n" + "=" * 78)
print("D) seed as a PATH SEGMENT / other endpoints")
print("=" * 78)
PATHS = ["/api/start/0x51A7C3D1", "/api/start/51A7C3D1", "/api/start/1370003921",
         "/api/audio/0x51A7C3D1", "/api/wav", "/api/audio", "/api/file",
         "/api/download", "/api/full", "/api/all", "/api/stream", "/api/flag",
         "/api/chunk", "/api/seed", "/api/key", "/api/status", "/api/info",
         "/api/config", "/api/health", "/healthz", "/metrics", "/debug",
         "/api/start?debug=1", "/api/chunks", "/api/manifest"]
for p in PATHS:
    for meth in ("GET", "POST"):
        st, body, hd = req(HOST + p, meth, b"" if meth == "POST" else None)
        if st != 404:
            print("  %-4s %-28s status=%s len=%s ct=%s %r" %
                  (meth, p, st, len(body), hd.get("Content-Type", ""), body[:100]))
        else:
            print("  %-4s %-28s 404" % (meth, p))

print("\n" + "=" * 78)
print("E) does ANY response differ from the baseline chunk0?")
print("=" * 78)
print("baseline chunk0 md5 = %s" % BASE_CHUNK0)
uniq = set()
for tag, st, ln, sid, tid, ws, o6 in results:
    if not sid:
        continue
    st2, cb, _ = req("%s/api/chunk/%s/0" % (HOST, sid))
    m = hashlib.md5(cb).hexdigest() if st2 == 200 else "ERR%s" % st2
    uniq.add(m)
    if m != BASE_CHUNK0:
        print("  *** %s -> chunk0 md5 %s DIFFERS (len=%s)" % (tag, m, len(cb)))
print("distinct chunk0 md5 across %d seed-bearing sessions: %d" % (len(results), len(uniq)))
print(uniq)
