#!/usr/bin/env python3
"""p9999b.py -- careful characterisation of 124.220.156.143:9999.

Findings so far: TCP handshake succeeds, nothing is ever sent, nothing we send
ever gets a reply, connection is not RST.  That is the signature of either
(a) a service that waits for an exact framed request, or
(b) a firewall/tarpit.

This probes framing hypotheses and measures the connection lifecycle.
"""
import socket, struct, time, sys

HOST, PORT = "124.220.156.143", 9999


def conn(timeout=6.0):
    s = socket.socket()
    s.settimeout(timeout)
    s.connect((HOST, PORT))
    return s


def try_case(label, payload, wait=3.0, close_after=True):
    try:
        s = conn()
    except Exception as e:
        print("  %-34s CONNECT-FAIL %s" % (label, e))
        return
    t0 = time.time()
    out = b""
    try:
        if payload:
            s.sendall(payload)
        s.settimeout(wait)
        while True:
            try:
                b = s.recv(65536)
            except socket.timeout:
                break
            if not b:
                out += b"<EOF>"
                break
            out += b
            if len(out) > 4000:
                break
    except Exception as e:
        out += ("<ERR %s>" % e).encode()
    dt = time.time() - t0
    # is it still alive?
    alive = "?"
    try:
        s.settimeout(0.5)
        s.sendall(b"\n")
        alive = "open"
    except Exception:
        alive = "dead"
    print("  %-34s sent=%-6d got=%-5d %.2fs still=%s %r" %
          (label, len(payload), len(out), dt, alive, out[:180]))
    if close_after:
        s.close()


print("=== 8000 still healthy? ===")
try:
    s = socket.socket(); s.settimeout(6); s.connect((HOST, 8000))
    s.sendall(b"GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
    d = s.recv(200)
    print("  8000 ->", d[:80])
    s.close()
except Exception as e:
    print("  8000 FAIL", e)

print("\n=== 9999 framing probes ===")
try_case("silent 8s", b"", wait=8.0)
try_case("single \\x00", b"\x00")
try_case("4x\\x00", b"\x00\x00\x00\x00")
try_case("len-prefix BE(4) empty", struct.pack(">I", 0))
try_case("len-prefix LE(4) empty", struct.pack("<I", 0))
try_case("len-prefix BE(4)=4 + seed", struct.pack(">I", 4) + struct.pack(">I", 0x51A7C3D1))
try_case("RWV1 magic", b"RWV1")
try_case("RWV1+28 zero", b"RWV1" + b"\x00" * 24)
try_case("menu '1\\n'", b"1\n")
try_case("menu '0\\n'", b"0\n")
try_case("'help\\n'", b"help\n")
try_case("'start\\n'", b"start\n")
try_case("'seed 0x51A7C3D1\\n'", b"seed 0x51A7C3D1\n")
try_case("big 4096 A", b"A" * 4096)
try_case("HTTP/1.0", b"GET / HTTP/1.0\r\n\r\n")
try_case("TLS hello", b"\x16\x03\x01\x00\x2e\x01\x00\x00\x2a\x03\x03" + b"\x00" * 40)

print("\n=== 9999 with long-lived idle: does the server ever speak? ===")
try:
    s = conn()
    s.settimeout(30)
    t0 = time.time()
    got = b""
    try:
        got = s.recv(4096)
    except socket.timeout:
        pass
    print("  waited %.1fs, got %d bytes %r" % (time.time() - t0, len(got), got[:200]))
    s.close()
except Exception as e:
    print("  FAIL", e)
