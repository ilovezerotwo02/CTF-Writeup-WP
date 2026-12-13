#!/usr/bin/env python3
"""portscan.py -- the challenge is categorised PWN, we were handed a live host
and never scanned it.  A pwn challenge normally exposes a remote binary on its
own port (9999/10000/1337/...), separate from the HTTP file server.
"""
import socket, concurrent.futures as cf, json, urllib.request

HOST = "124.220.156.143"
PORTS = ([8000, 8080, 80, 443, 3000, 5000, 5001]
         + list(range(9990, 10011))
         + [1337, 1234, 4321, 8888, 9000, 9001, 7777, 6666, 31337, 31338,
            20000, 30000, 40000, 50000, 10001, 10002, 10003, 5555, 5556,
            2222, 22222, 4444, 6000, 7000, 8888])


def probe(p, timeout=2.0):
    try:
        s = socket.socket()
        s.settimeout(timeout)
        rc = s.connect_ex((HOST, p))
        if rc != 0:
            s.close()
            return None
        # try a read: banners
        banner = b""
        try:
            s.settimeout(1.5)
            s.sendall(b"\n")
            banner = s.recv(256)
        except Exception:
            pass
        s.close()
        return (p, banner[:80])
    except Exception:
        return None


print("scanning %s ..." % HOST)
open_ports = []
with cf.ThreadPoolExecutor(max_workers=32) as ex:
    for r in ex.map(probe, sorted(set(PORTS))):
        if r:
            open_ports.append(r)
            print("  OPEN %5d  banner=%r" % (r[0], r[1]))
print("open: %d" % len(open_ports))

print("\n=== HTTP on each open port ===")
for p, _ in open_ports:
    for scheme in ("http", "https"):
        url = "%s://%s:%d/" % (scheme, HOST, p)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=4) as r:
                b = r.read(400)
                print("  %-32s -> %s len<%s>\n     head=%r" % (url, r.status,
                      r.headers.get("Content-Length"), b[:200]))
        except Exception as e:
            print("  %-32s -> %s" % (url, type(e).__name__ + " " + str(e)[:70]))

print("\n=== the 50-byte vs 144-byte error bodies on :8000 ===")
for path in ["/api/chunk/8FKiEuddRX_06hBAziLRSA/0",
             "/api/chunk/xxxxxxxxxxxxxxxxxxxxxx/0",
             "/api/chunk/8FKiEuddRX_06hBAziLRSA/-1",
             "/api/chunk/8FKiEuddRX_06hBAziLRSA/700"]:
    try:
        with urllib.request.urlopen("http://%s:8000%s" % (HOST, path), timeout=8) as r:
            print("  %-46s -> %s %r" % (path, r.status, r.read(300)))
    except urllib.error.HTTPError as e:
        print("  %-46s -> %s %r" % (path, e.code, e.read(300)))
    except Exception as e:
        print("  %-46s -> ERR %s" % (path, e))
